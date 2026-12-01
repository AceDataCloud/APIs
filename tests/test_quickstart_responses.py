"""Every first-call example includes a readable, parseable response at that step."""

import json
from pathlib import Path
import re
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]


def quickstart(text):
    match = re.search(r"^## Quick ?[Ss]tart\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1) if match else None


def response_blocks(text):
    return [json.loads(value) for value in re.findall(r"```json\n(.*?)\n```", text, re.S)]


class QuickstartResponsesTests(unittest.TestCase):
    def test_responses_guide_uses_placeholders_and_valid_protocol_examples(self):
        path = ROOT / "openai/docs/openai_responses_api_integration_guide.md"
        text = path.read_text()
        tokens = re.findall(r"(?i)Bearer\s+([^\s\"'\\\\]+)", text)
        self.assertGreaterEqual(len(tokens), 5)
        self.assertTrue(all(token == "YOUR_API_TOKEN" for token in tokens), "Authorization examples must contain only the reviewed placeholder")
        self.assertTrue(response_blocks(text))
        self.assertNotIn("/openai/chat/completions", text)
        events = [json.loads(line[6:]) for line in text.splitlines() if line.startswith("data: ")]
        self.assertTrue(events)
        self.assertEqual(events[-1]["type"], "response.completed")
        section = text.split("## Gemini 3.8 Flash and Gemini 4\n", 1)[1].split("\n## ", 1)[0]
        request, = response_blocks(section)
        self.assertEqual(request["model"], "gemini-4-neon")
        self.assertTrue(request["input"])
        self.assertIs(request["store"], False)
        for field in ("previous_response_id", "function_call_output", "call_id", "response.output_text.delta"):
            self.assertIn(field, section)

    def test_messages_guide_keeps_required_fields_and_model_specific_tool_results(self):
        text = (ROOT / "claude/docs/claude_messages_api_integration_guide.md").read_text()
        for title, model in (("Gemini 3.8 Flash and Gemini 4", "gemini-3.8-flash"), ("Grok", "grok-4.7")):
            section = text.split("## " + title + "\n", 1)[1].split("\n## ", 1)[0]
            request, = response_blocks(section)
            self.assertEqual(request["model"], model)
            self.assertGreater(request["max_tokens"], 0)
            self.assertTrue(request["messages"])
        for field in ("message_stop", "tool_result", "tool_use_id", "200,000 tokens or more"):
            self.assertIn(field, text)

    def test_all_api_quickstarts_include_response_json_after_the_request(self):
        mappings = yaml.safe_load((ROOT / "sync.yaml").read_text())["mappings"]
        paths = [ROOT / "README.md"] + [
            ROOT / service / "README.md" for service in mappings if service not in {"sora", "coze"}
        ]
        for path in paths:
            with self.subTest(readme=path.relative_to(ROOT)):
                content = path.read_text()
                section = quickstart(content)
                self.assertIsNotNone(section)
                blocks = response_blocks(section)
                self.assertTrue(blocks)
                self.assertTrue(all(isinstance(value, dict) and value for value in blocks))
                self.assertRegex(section, r"(?i)response JSON")
                self.assertLess(section.index("```bash"), section.index("```json"))
                self.assertNotIn("create-api-key-en.png", content)

    def test_async_quickstarts_show_acceptance_processing_and_completion(self):
        mappings = yaml.safe_load((ROOT / "sync.yaml").read_text())["mappings"]
        for service in mappings:
            path = ROOT / service / "README.md"
            section = quickstart(path.read_text())
            if not section or not re.search(r'"async"\s*:\s*true', section):
                continue
            with self.subTest(service=service):
                self.assertIn("### Submission response JSON", section)
                self.assertIn("### Processing response JSON", section)
                self.assertIn("### Completed response JSON", section)
                accepted, processing, completed = response_blocks(section)
                self.assertIn("task_id", accepted)
                self.assertTrue(processing)
                self.assertTrue(completed)
                self.assertNotEqual(processing, completed)
                self.assertIn("TASK_ID", json.dumps(accepted))
                self.assertIn("TASK_ID", json.dumps(processing))
                self.assertIn("TASK_ID", json.dumps(completed))

    def test_image_and_3d_secondary_quickstarts_have_response_examples(self):
        for service, title in (("openai", "Generate an image with GPT Image 2.6"), ("tripo", "Generate a model")):
            text = (ROOT / service / "README.md").read_text()
            section = text.split("## " + title + "\n", 1)[1].split("\n## ", 1)[0]
            with self.subTest(service=service):
                self.assertTrue(response_blocks(section))
                self.assertRegex(section, r"(?i)response JSON")

    def test_async_result_examples_keep_service_specific_nesting(self):
        rows = {
            "happyhorse": lambda value: value["response"]["data"][0]["video_url"],
            "acemusic": lambda value: value["response"]["data"][1]["audio_url"],
            "seedance": lambda value: value["response"]["data"]["content"]["video_url"],
            "minimax": lambda value: value["task"]["content"]["url"],
            "maestro": lambda value: value["response"]["data"]["variants"][0]["output_url"],
            "digitalhuman": lambda value: value["response"]["video_url"],
        }
        for service, output in rows.items():
            with self.subTest(service=service):
                blocks = response_blocks(quickstart((ROOT / service / "README.md").read_text()))
                self.assertTrue(output(blocks[-1]).startswith("https://"))


    def test_aichat_management_examples_keep_endpoint_specific_contracts(self):
        rows = (
            ("aichat/README.md", {"retrieve", "retrieve_batch", "update", "delete", "share", "unshare"}),
            ("aichat/docs/aichat_conversations_api_integration_guide.md", {"retrieve", "retrieve_batch", "update", "delete"}),
        )
        sections = []
        for filename, actions in rows:
            text = (ROOT / filename).read_text()
            section = text.split("## Conversation management and billing\n", 1)[1].split("\n## ", 1)[0]
            sections.append(section)
            requests = [json.loads(body) for body in re.findall(r"`(\{\"action\":.*?\})`", section)]
            with self.subTest(guide=filename):
                self.assertEqual({body["action"] for body in requests}, actions)
                self.assertEqual(len(requests), len(actions))
                self.assertIn("0 Credits", section)
                self.assertIn("case-sensitive", section)
                for body in requests:
                    self.assertNotIn("model", body)
                    self.assertNotIn("question", body)
                    if body["action"] != "retrieve_batch":
                        self.assertEqual(body["id"], "CONVERSATION_ID")
                self.assertIn("platform-credential-create?lang=en", text)
                self.assertIn("get-api-key-en.png", text)
        v2, v1 = sections
        self.assertIn("public read-only snapshot", v2)
        self.assertIn("`share_id` and `shared_at`", v2)
        self.assertIn("`total` is the matching count", v2)
        self.assertIn("`success: true`", v2)
        self.assertIn("`count` is the result count", v1)
        self.assertIn("`deleted: true`", v1)
        self.assertIn("`id`, `title` and `messages`", v1)
        batch, = [json.loads(body) for body in re.findall(r"`(\{\"action\":.*?\})`", v1)
                  if json.loads(body)["action"] == "retrieve_batch"]
        self.assertEqual(batch["ids"], ["CONVERSATION_ID"])

    def test_gemini_native_pricing_and_public_models_are_documented(self):
        guide = (ROOT / "gemini/docs/gemini_generate_content_api_integration_guide.md").read_text()
        pricing = guide.split("### Native pricing\n", 1)[1].split("\n### ", 1)[0]
        for model in ("gemini-4-argon", "gemini-4-carbon", "gemini-4-hydrogen", "gemini-4-neon"):
            self.assertIn(f"`{model}`", pricing)
            self.assertIn(f"| `{model}` |", guide)
        for requirement in ("70%", "Google Gemini API Standard", "maximum-package Credits exchange rate",
                            "thinking tokens", "cache-read rate", "Tool-use prompt tokens",
                            "2026-12-01", "2026-11-30", "$4", "$20", "$0.20", "Hydrogen and Neon rates are unchanged",
                            "optional preview", "finalized bill"):
            self.assertIn(requirement, pricing)
        self.assertNotIn("native Generate Content is temporarily unavailable", guide)
        readme = (ROOT / "gemini/README.md").read_text()
        self.assertIn("gemini_generate_content_api_integration_guide.md#native-pricing", readme)
        self.assertIn("/v1beta", readme)

    def test_suno_quickstart_keeps_same_task_and_recorded_v6_results(self):
        readme = (ROOT / 'suno/README.md').read_text()
        accepted, pending, completed = response_blocks(quickstart(readme))
        self.assertEqual(accepted['task_id'], pending['id'])
        self.assertEqual(pending['id'], completed['id'])
        self.assertEqual(completed['id'], completed['response']['task_id'])
        self.assertIsNone(pending['finished_at'])
        self.assertGreater(completed['finished_at'], completed['created_at'])
        self.assertEqual(pending['request'], completed['request'])
        self.assertEqual('chirp-v6', completed['request']['model'])
        self.assertEqual('A song for Christmas', completed['request']['prompt'])
        self.assertTrue(completed['response']['success'])
        for track in completed['response']['data']:
            self.assertEqual('succeeded', track['state'])
            self.assertEqual('chirp-v6', track['model'])
            self.assertEqual(f"https://cdn.acedata2.cloud/suno/{track['id']}.mp3", track['audio_url'])
            self.assertGreater(track['duration'], 0)
        self.assertIn('response.data[0].file_url', readme)

    def test_suno_workflow_guides_have_parseable_recorded_results(self):
        guides = {}
        for name in ('audios_generation', 'midi', 'mp4', 'persona', 'tasks', 'timing', 'vox', 'wav'):
            text = (ROOT / f'suno/docs/suno_{name}_api_integration_guide.md').read_text()
            with self.subTest(guide=name):
                guides[name] = response_blocks(text)
                self.assertTrue(guides[name])
                self.assertNotIn('media.example.com', text)
                self.assertNotIn('chirp-auk', text)
        self.assertFalse(guides['mp4'][0]['success'])
        self.assertEqual('api_error', guides['mp4'][0]['error']['code'])
        midi = guides['midi'][0]['data'][0]['instruments'][0]
        self.assertEqual('drums', midi['name'])
        self.assertTrue(midi['notes'])
        self.assertNotIn('file_url', guides['midi'][0]['data'][0])
        self.assertTrue(guides['timing'][0]['data']['aligned_lyrics'][0]['words'])
        self.assertEqual('4527477a-15b9-4278-9bb6-f0aed89559a7', guides['vox'][0]['data']['id'])
        self.assertTrue(guides['wav'][0]['data'][0]['file_url'].endswith('.wav'))
        audio = (ROOT / 'suno/docs/suno_audios_generation_api_integration_guide.md').read_text()
        for requirement in ('available: false', '503 availability_unknown', 'exactly one valid UUID',
                            'For `remaster`, omit `model`', 'integer hint from 10 to 360'):
            self.assertIn(requirement, audio)
        midi_text = (ROOT / 'suno/docs/suno_midi_api_integration_guide.md').read_text()
        self.assertIn('one completed stem', midi_text)
        self.assertIn('not a downloadable `.mid` file', midi_text)

    def test_model_specific_task_states_and_seedance_output_variants_are_documented(self):
        maestro = quickstart((ROOT / "maestro/README.md").read_text())
        _, pending, completed = response_blocks(maestro)
        self.assertEqual(pending["status"], "producing")
        self.assertNotIn("type", pending)
        seedance = quickstart((ROOT / "seedance/README.md").read_text())
        self.assertIn("response.data.content?.video_url ?? response.data.video_url", seedance)
