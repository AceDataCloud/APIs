import contextlib
import copy
import importlib.util
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

COZE = Path(__file__).resolve().parents[1] / "coze"
spec = importlib.util.spec_from_file_location(
    "openai_model_updater", COZE / "update_openai_models.py"
)
updater = importlib.util.module_from_spec(spec)
with patch.object(sys, "path", [str(COZE), *sys.path]):
    spec.loader.exec_module(updater)


class OpenAIModelGenerationTests(unittest.TestCase):
    def test_astra_63_is_in_each_supported_protocol_without_retired_models(self):
        services = ("openai", "claude", "aichat")
        retired = {"gpt-4o-2024-05-13", "gpt-4o-all", "gpt-4o-image", "gpt-5-all", "gpt-5.1-all"}
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        for api_id, path in updater.selected_contracts(services).items():
            with self.subTest(path=path):
                models = updater.model_enum(snapshot["contracts"][api_id]["definition"], path)
                self.assertIn("gpt-6.3-astra", models)
                self.assertTrue({"gpt-6.2-astra", "gpt-6.2-sol"} <= set(models))
                self.assertFalse(retired & set(models))
                for name in updater.selected_outputs(services):
                    if not name.endswith(".json") or name == updater.OUTPUTS[0]:
                        continue
                    document = json.loads((COZE / name).read_text())
                    if path in document["paths"]:
                        self.assertEqual(models, updater.model_enum(document, path))

    def test_responses_and_messages_models_stay_in_their_protocols(self):
        gemini = {
            "gemini-3.8-flash", "gemini-4-argon", "gemini-4-carbon",
            "gemini-4-hydrogen", "gemini-4-neon",
        }
        grok = {"grok-4.7", "grok-4.5", "grok-4", "grok-3"}
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        for service, models in (("openai-responses", gemini), ("claude-messages", gemini | grok)):
            contract, = updater.selected_contracts((service,)).items()
            api_id, path = contract
            expected = updater.model_enum(snapshot["contracts"][api_id]["definition"], path)
            self.assertTrue(models <= set(expected))
            for name in updater.selected_outputs((service,)):
                if not name.endswith(".json") or name == updater.OUTPUTS[0]:
                    continue
                document = json.loads((COZE / name).read_text())
                self.assertEqual(expected, updater.model_enum(document, path))
                if service == "openai-responses":
                    fields = document["paths"][path]["post"]["requestBody"]["content"]["application/json"]["schema"]["properties"]
                    self.assertNotIn("default", fields["store"])
                    self.assertIn("false", fields["store"]["description"])
                    self.assertFalse(gemini & set(updater.model_enum(document, "/openai/chat/completions")))
                else:
                    self.assertFalse((gemini | grok) & set(updater.model_enum(document, "/v1/messages/count_tokens")))

    def test_compatibility_aliases_follow_each_published_contract(self):
        claude = {"claude-opus-5-6", "claude-sonnet-5-6"}
        helium = {"gemini-helium"}
        deepseek = {"deepseek-v4.1-flash-1214"}
        all_aliases = claude | helium | deepseek | {"MiniMax-M4"}
        expected = {
            "/v1/chat/completions": claude,
            "/v1/messages": all_aliases,
            "/v1/messages/count_tokens": set(),
            "/openai/responses": all_aliases,
            "/openai/chat/completions": set(),
            "/gemini/chat/completions": helium,
            "/v1/models/{model}:generateContent": set(),
            "/aichat/conversations": deepseek,
            "/aichat2/conversations": helium | deepseek,
        }
        services = ("claude-chat", "claude", "openai", "gemini-chat", "gemini-native", "deepseek")
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        outputs = [
            json.loads((COZE / name).read_text())
            for name in updater.selected_outputs(services)[1:] if name.endswith(".json")
        ]
        for api_id, path in updater.selected_contracts(services).items():
            with self.subTest(path=path):
                definition = snapshot["contracts"][api_id]["definition"]
                models = updater.model_enum(definition, path)
                self.assertEqual(expected[path], all_aliases.intersection(models))
                for document in outputs:
                    if path in document["paths"]:
                        plugin_models = updater.model_enum(document, path)
                        self.assertEqual(expected[path], all_aliases.intersection(plugin_models))
        deepseek_plugin = json.loads((COZE / "plugins/deepseek.json").read_text())
        self.assertEqual({"/aichat/conversations"}, set(deepseek_plugin["paths"]))

    def test_responses_background_is_not_a_request_option(self):
        service = ("openai-responses",)
        (api_id, path), = updater.selected_contracts(service).items()
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        documents = [snapshot["contracts"][api_id]["definition"]]
        for name in updater.selected_outputs(service)[1:]:
            if name.endswith(".json"):
                documents.append(json.loads((COZE / name).read_text()))
        for document in documents:
            schema = document["paths"][path]["post"]["requestBody"]["content"]["application/json"]["schema"]
            self.assertNotIn("background", schema["properties"])
            self.assertTrue({"model", "input"} <= set(schema["required"]))

    def test_native_gemini_image_models_and_parts_match_the_plugin(self):
        service = ("gemini-native",)
        (api_id, path), = updater.selected_contracts(service).items()
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        definition = snapshot["contracts"][api_id]["definition"]
        plugin = json.loads((COZE / "plugins/gemini.json").read_text())
        models = {"gemini-3.1-flash-lite-image", "gemini-nano-banana-2.1", "gemini-nano-banana-3"}
        self.assertTrue(models <= set(updater.model_enum(definition, path)))
        self.assertFalse(models & set(updater.model_enum(definition, path.replace(":generateContent", ":streamGenerateContent"))))
        self.assertFalse(models & set(updater.model_enum(plugin, "/gemini/chat/completions")))
        self.assertEqual(updater.model_enum(definition, path), updater.model_enum(plugin, path))
        for document in (definition, plugin):
            op = document["paths"][path]["post"]
            schema = op["requestBody"]["content"]["application/json"]["schema"]
            self.assertIn("contents", schema["required"])
            self.assertNotIn("model", schema["properties"])
            config = schema["properties"]["generationConfig"]["properties"]
            self.assertEqual(config["imageConfig"]["properties"]["imageSize"]["enum"],
                             ["512", "512px", "0.5K", "1024px", "1K", "2K", "4K", "8K"])
            reply = op["responses"]["200"]["content"]["application/json"]["schema"]
            candidate = reply["properties"]["candidates"]["items"]["properties"]
            parts = candidate["content"]["properties"]["parts"]["items"]["properties"]
            self.assertTrue({"inlineData", "fileData", "thoughtSignature"} <= set(parts))
            self.assertEqual(parts["inlineData"]["properties"]["data"]["format"], "byte")

    def test_single_protocol_regeneration_changes_only_selected_models(self):
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        for services in (("openai-responses",), ("claude-messages",)):
            with self.subTest(services=services), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                for name in ("catalog", "plugins"):
                    shutil.copytree(COZE / name, root / name)
                for name in updater.selected_outputs(services):
                    target = root / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(COZE / name, target)
                before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
                (root / "openapi").mkdir()
                for api_id, path in updater.selected_contracts(services).items():
                    source = copy.deepcopy(snapshot["contracts"][api_id]["definition"])
                    updater.model_enum(source, path).append("fixture-protocol-model")
                    (root / "openapi" / f"{api_id}.json").write_text(json.dumps(source))
                updated = updater.update_snapshot(snapshot, root, ["fixture-protocol-model"], "revision", services)
                with contextlib.redirect_stdout(io.StringIO()):
                    updater.regenerate(root, updated, services)
                after = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
                changed = {str(name) for name in before if before[name] != after[name]}
                self.assertEqual(changed, set(updater.selected_outputs(services)))
                for name in updater.selected_outputs(services):
                    if not name.endswith(".json") or name == updater.OUTPUTS[0]:
                        continue
                    document = json.loads((root / name).read_text())
                    for api_id, path in updater.selected_contracts(services).items():
                        self.assertEqual(updater.model_enum(document, path)[-1], "fixture-protocol-model")
                    untouched = "/openai/chat/completions" if services == ("openai-responses",) else "/v1/messages/count_tokens"
                    original = json.loads((COZE / name).read_text())
                    self.assertEqual(document["paths"][untouched], original["paths"][untouched])
                with contextlib.redirect_stdout(io.StringIO()):
                    updater.regenerate(root, updated, services)
                self.assertEqual(after, {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()})

    def test_operation_specific_targets_match_snapshot_model_contracts(self):
        expected = {
            "aichat-v2": ("gemini-4-neon",),
            "claude-chat": ("gpt-5.6-sol-fast",),
            "gemini-chat": ("gemini-4-carbon", "gemini-4-hydrogen", "gemini-4-neon"),
            "gemini-native": ("gemini-4-carbon", "gemini-4-hydrogen", "gemini-4-neon"),
            "glm": ("glm-4.5", "glm-4.5v"),
            "nano-banana": ("nano-banana-2.1",),
            "openai-embeddings": ("text-embedding-3-small", "text-embedding-3-large"),
        }
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        for service, additions in expected.items():
            contracts = updater.selected_contracts((service,))
            for api_id, path in contracts.items():
                wanted = updater.model_enum(snapshot["contracts"][api_id]["definition"], path)
                self.assertTrue(set(additions) <= set(wanted))
                for name in updater.selected_outputs((service,)):
                    if not name.endswith(".json") or name == updater.OUTPUTS[0]:
                        continue
                    document = json.loads((COZE / name).read_text())
                    self.assertEqual(wanted, updater.model_enum(document, path))
        claude = json.loads((COZE / "imports/claude.json").read_text())
        self.assertIn("claude-sonnet-5-5", updater.model_enum(claude, "/v1/messages"))
        self.assertNotIn("claude-sonnet-5-5", updater.model_enum(claude, "/v1/chat/completions"))
        openai = json.loads((COZE / "imports/openai.json").read_text())
        self.assertNotIn("text-embedding-ada-002", updater.model_enum(openai, "/openai/embeddings"))

    def test_retirement_updates_multipart_models_and_removes_invalid_defaults(self):
        services = ("gpt-image",)
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        before = copy.deepcopy(snapshot)
        retired = "fixture-retired-model"
        with tempfile.TemporaryDirectory() as temp:
            backend = Path(temp)
            (backend / "openapi").mkdir()
            for api_id, path in updater.selected_contracts(services).items():
                definition = snapshot["contracts"][api_id]["definition"]
                source = copy.deepcopy(definition)
                content = definition["paths"][path]["post"]["requestBody"]["content"]
                source_content = source["paths"][path]["post"]["requestBody"]["content"]
                for media_type, media in content.items():
                    field = media["schema"]["properties"]["model"]
                    field["enum"].append(retired)
                    field["default"] = retired
                    source_field = source_content[media_type]["schema"]["properties"]["model"]
                    source_field.pop("default", None)
                    if media_type == "application/json":
                        source_field["default"] = "gpt-image-2"
                (backend / "openapi" / f"{api_id}.json").write_text(json.dumps(source))
            updated = updater.update_snapshot(snapshot, backend, [], "revision", services, [retired])
            self.assertEqual(updated, updater.update_snapshot(updated, backend, [], "revision", services, [retired]))
            for api_id, path in updater.selected_contracts(services).items():
                content = updated["contracts"][api_id]["definition"]["paths"][path]["post"]["requestBody"]["content"]
                for media_type, media in content.items():
                    field = media["schema"]["properties"]["model"]
                    self.assertNotIn(retired, field["enum"])
                    if media_type == "application/json":
                        self.assertEqual("gpt-image-2", field["default"])
                    else:
                        self.assertNotIn("default", field)
                original = before["contracts"][api_id]["definition"]
                self.assertEqual(updater.model_enum(original, path), updater.model_enum(updated["contracts"][api_id]["definition"], path))

    def test_current_glm_models_follow_endpoint_specific_contracts(self):
        models = {"glm-5.4", "glm-5.3-flash", "glm-5.3-flashx"}
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        for service in ("glm", "claude", "aichat"):
            for api_id, path in updater.selected_contracts((service,)).items():
                self.assertTrue(models <= set(updater.model_enum(snapshot["contracts"][api_id]["definition"], path)))
        for service in ("openai", "claude-chat"):
            for api_id, path in updater.selected_contracts((service,)).items():
                self.assertFalse(models & set(updater.model_enum(snapshot["contracts"][api_id]["definition"], path)))

    def test_native_model_refresh_keeps_model_in_the_path_only(self):
        services = ("gemini-native",)
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        model = "fixture-native-model"
        api_id, path = next(iter(updater.selected_contracts(services).items()))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("catalog", "plugins"):
                shutil.copytree(COZE / name, root / name)
            (root / "openapi").mkdir()
            definition = copy.deepcopy(snapshot["contracts"][api_id]["definition"])
            updater.model_enum(definition, path).append(model)
            (root / "openapi" / f"{api_id}.json").write_text(json.dumps(definition))
            updated = updater.update_snapshot(snapshot, root, [model], "revision", services)
            with contextlib.redirect_stdout(io.StringIO()):
                updater.regenerate(root, updated, services)
            document = json.loads((root / "plugins/gemini.json").read_text())
            self.assertIn(model, updater.model_enum(document, path))
            body = document["paths"][path]["post"]["requestBody"]["content"]["application/json"]["schema"]
            self.assertNotIn("model", body.get("properties", {}))
            self.assertNotIn(model, updater.model_enum(document, "/gemini/chat/completions"))

    def test_image_additions_keep_compatible_aliases_in_both_plugins(self):
        services = ("gpt-image",)
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        model = "fixture-compatible-image-alias"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("catalog", "plugins"):
                shutil.copytree(COZE / name, root / name)
            for name in updater.selected_outputs(services):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(COZE / name, target)
            (root / "openapi").mkdir()
            for api_id, path in updater.selected_contracts(services).items():
                definition = copy.deepcopy(snapshot["contracts"][api_id]["definition"])
                updater.model_enum(definition, path).append(model)
                (root / "openapi" / f"{api_id}.json").write_text(json.dumps(definition))
            updated = updater.update_snapshot(snapshot, root, [model], "fixture-revision", services)
            with contextlib.redirect_stdout(io.StringIO()):
                updater.regenerate(root, updated, services)
            for service in ("gpt-image", "openai"):
                for directory in ("plugins", "imports"):
                    document = json.loads((root / directory / f"{service}.json").read_text())
                    for path in updater.selected_contracts(services).values():
                        self.assertIn(model, updater.model_enum(document, path))
            self.assertEqual(updater.update_snapshot(updated, root, [model], "fixture-revision", services), updated)

    def test_selected_compatibility_contracts_preserve_other_snapshot_content(self):
        services = ("claude", "aichat")
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        before = copy.deepcopy(snapshot)
        contracts = updater.selected_contracts(services)
        with tempfile.TemporaryDirectory() as temp:
            backend = Path(temp)
            (backend / "openapi").mkdir()
            for api_id, path in contracts.items():
                definition = copy.deepcopy(snapshot["contracts"][api_id]["definition"])
                updater.model_enum(definition, path).append("fixture-new-model")
                (backend / "openapi" / f"{api_id}.json").write_text(json.dumps(definition))
            updated = updater.update_snapshot(snapshot, backend, ["fixture-new-model"], "revision", services)
            self.assertEqual(snapshot, before)
            self.assertEqual(updater.update_snapshot(updated, backend, ["fixture-new-model"], "revision", services), updated)
            for api_id, path in contracts.items():
                contract = updated["contracts"][api_id]
                self.assertEqual(updater.model_enum(contract["definition"], path).pop(), "fixture-new-model")
                updates = contract["backend_model_enum_updates"]
                provenance = updates.pop()
                if not updates:
                    contract.pop("backend_model_enum_updates")
                self.assertEqual(provenance["revision"], "revision")
                self.assertEqual(provenance["models_added"], ["fixture-new-model"])
            self.assertEqual(updated, before)

    def test_deepseek_retirement_requires_backend_absence_and_rebuilds_the_service_plugin(self):
        services = ("deepseek",)
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        active, retired = "deepseek-test-active", "deepseek-test-retired"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("catalog", "plugins"):
                shutil.copytree(COZE / name, root / name)
            (root / "openapi").mkdir()
            contracts = updater.selected_contracts(services)
            for api_id, path in contracts.items():
                definition = snapshot["contracts"][api_id]["definition"]
                updater.model_enum(definition, path).append(retired)
                source = copy.deepcopy(definition)
                ids = updater.model_enum(source, path)
                ids.remove(retired)
                ids.append(active)
                (root / "openapi" / f"{api_id}.json").write_text(json.dumps(source))
            with self.assertRaisesRegex(ValueError, "still present"):
                updater.update_snapshot(snapshot, root, [active], "revision", services, [active])
            updated = updater.update_snapshot(snapshot, root, [active], "revision", services, [retired])
            self.assertEqual(updater.update_snapshot(updated, root, [active], "revision", services, [retired]), updated)
            with contextlib.redirect_stdout(io.StringIO()):
                updater.regenerate(root, updated, services)
            for api_id, path in contracts.items():
                contract = updated["contracts"][api_id]
                self.assertNotIn(retired, updater.model_enum(contract["definition"], path))
                self.assertEqual(contract["backend_model_enum_updates"][-1]["models_removed"], [retired])
            plugin = json.loads((root / "plugins/deepseek.json").read_text())
            ids = updater.model_enum(plugin, "/aichat/conversations")
            self.assertIn(active, ids)
            self.assertNotIn(retired, ids)

    def test_selected_additions_preserve_historical_contracts_and_defaults(self):
        snapshot = json.loads((COZE / updater.OUTPUTS[0]).read_text())
        before = copy.deepcopy(snapshot)
        with tempfile.TemporaryDirectory() as temp:
            backend = Path(temp)
            (backend / "openapi").mkdir()
            for api_id, path in updater.CONTRACTS.items():
                definition = copy.deepcopy(snapshot["contracts"][api_id]["definition"])
                updater.model_enum(definition, path).append("fixture-new-model")
                (backend / "openapi" / f"{api_id}.json").write_text(json.dumps(definition))
            updated = updater.update_snapshot(snapshot, backend, ["fixture-new-model"], "revision")
            self.assertEqual(snapshot, before)
            self.assertEqual(
                updater.update_snapshot(updated, backend, ["fixture-new-model"], "revision"),
                updated,
            )
            for api_id, path in updater.CONTRACTS.items():
                contract = updated["contracts"][api_id]
                self.assertEqual(updater.model_enum(contract["definition"], path).pop(), "fixture-new-model")
                updates = contract["backend_model_enum_updates"]
                provenance = updates.pop()
                if not updates:
                    contract.pop("backend_model_enum_updates")
                self.assertEqual(provenance["revision"], "revision")
                self.assertEqual(provenance["models_added"], ["fixture-new-model"])
                self.assertEqual(len(provenance["source_file_sha256"]), 64)
            self.assertEqual(updated, before)
            with self.assertRaises(ValueError):
                updater.update_snapshot(snapshot, backend, ["absent-model"], "revision")
            self.assertEqual(snapshot, before)

    def test_regeneration_preserves_unrelated_services_and_only_updates_allowlisted_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("catalog", "plugins"):
                shutil.copytree(COZE / name, root / name)
            for name in updater.OUTPUTS:
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(COZE / name, target)
            marker = root / "unrelated.json"
            marker.write_text("keep this file verbatim\n")
            before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            snapshot = json.loads((root / updater.OUTPUTS[0]).read_text())
            for api_id, path in updater.CONTRACTS.items():
                updater.model_enum(snapshot["contracts"][api_id]["definition"], path).append("fixture-new-model")
            with contextlib.redirect_stdout(io.StringIO()):
                updater.regenerate(root, snapshot)
            after = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            changed = {str(name) for name in before.keys() | after.keys() if before.get(name) != after.get(name)}
            self.assertEqual(changed, set(updater.OUTPUTS))
            for name in ("plugins/openai.json", "imports/openai.json"):
                document = json.loads((root / name).read_text())
                for path in updater.CONTRACTS.values():
                    self.assertIn("fixture-new-model", updater.model_enum(document, path))
            self.assertEqual(marker.read_text(), "keep this file verbatim\n")

    def test_compatibility_regeneration_keeps_excluded_aichat_plugin_absent(self):
        services = ("claude", "aichat")
        outputs = updater.selected_outputs(services)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("catalog", "plugins"):
                shutil.copytree(COZE / name, root / name)
            for name in outputs:
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(COZE / name, target)
            before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            snapshot = json.loads((root / updater.OUTPUTS[0]).read_text())
            for api_id, path in updater.selected_contracts(services).items():
                updater.model_enum(snapshot["contracts"][api_id]["definition"], path).append("fixture-new-model")
            with contextlib.redirect_stdout(io.StringIO()):
                updater.regenerate(root, snapshot, services)
            after = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            changed = {str(name) for name in before.keys() | after.keys() if before.get(name) != after.get(name)}
            self.assertEqual(changed, set(outputs))
            for name in ("plugins/claude.json", "imports/claude.json"):
                document = json.loads((root / name).read_text())
                for path in updater.SERVICE_CONTRACTS["claude"].values():
                    self.assertIn("fixture-new-model", updater.model_enum(document, path))
            self.assertFalse((root / "plugins/aichat.json").exists())
            self.assertFalse((root / "imports/aichat.json").exists())
            with contextlib.redirect_stdout(io.StringIO()):
                updater.regenerate(root, snapshot, services)
            self.assertEqual(after, {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()})


if __name__ == "__main__":
    unittest.main()
