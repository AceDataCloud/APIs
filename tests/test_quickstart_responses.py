"""Every first-call example includes a readable, parseable response at that step."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import re
import unittest
from unittest.mock import call, patch

import yaml
from jsonschema import ValidationError
from openapi_schema_validator import OAS30Validator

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

    def test_recent_glm_localization_and_image_guidance_keeps_first_call_intact(self):
        glm = (ROOT / 'glm/README.md').read_text()
        for model in ('glm-5.4', 'glm-5.3-flash', 'glm-5.3-flashx'):
            self.assertIn(f'`{model}`', glm)
        self.assertIn('/v1/messages/count_tokens', glm)
        self.assertIn('max_tokens', glm)
        self.assertIn('choices[0].message.content', glm)
        self.assertIn('"model": "glm-5.3"', quickstart(glm))
        localization = (ROOT / 'localization/README.md').read_text()
        self.assertIn('`gpt-4o-mini`', localization)
        self.assertIn('default when `model` is omitted', localization)
        for filename in ('nanobanana/README.md', 'nanobanana/docs/nano_banana_images_api_integration_guide.md'):
            text = (ROOT / filename).read_text()
            self.assertIn('omit `aspect_ratio`', text)
            self.assertIn('actual pixel dimensions depend on the model', text)
            self.assertIn('resolution: "2K"', text)
        for service in ('glm', 'localization', 'nanobanana'):
            text = (ROOT / service / 'README.md').read_text()
            self.assertIn('get-api-key-en.png', text)
            self.assertIn('platform-credential-create?lang=en', text)
            self.assertTrue(response_blocks(quickstart(text)))

    def test_all_api_quickstarts_include_response_json_after_the_request(self):
        mappings = yaml.safe_load((ROOT / "sync.yaml").read_text())["mappings"]
        paths = [ROOT / "README.md"] + [
            ROOT / service / "README.md" for service in mappings if service not in {"sora", "coze", "digitalhuman"}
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
                task_id = accepted["task_id"]
                self.assertIsInstance(task_id, str)
                self.assertTrue(task_id)
                self.assertIn(json.dumps(task_id), json.dumps(processing))
                self.assertIn(json.dumps(task_id), json.dumps(completed))

    def test_deepseek_quickstart_uses_the_public_chat_route(self):
        text = (ROOT / "deepseek/README.md").read_text()
        section = quickstart(text)
        self.assertIn("https://api.acedata.cloud/v1/chat/completions", section)
        self.assertNotIn("/deepseek/chat/completions", text)
        request = json.loads(re.search(r"--data '(.*?)'", section, re.S)[1])
        response, = response_blocks(section)
        self.assertEqual(request["model"], "deepseek-flash")
        self.assertEqual(response["model"], request["model"])
        self.assertTrue(request["messages"][0]["content"])
        self.assertTrue(response["choices"][0]["message"]["content"])

    def test_image_secondary_quickstart_has_response_examples(self):
        text = (ROOT / "openai/README.md").read_text()
        section = text.split("## Generate an image with GPT Image 2.6\n", 1)[1].split("\n## ", 1)[0]
        self.assertTrue(response_blocks(section))
        self.assertRegex(section, r"(?i)response JSON")

    def test_tripo_quickstart_generates_and_queries_the_same_task_without_retry_headers(self):
        service = ROOT / 'tripo'
        section = quickstart((service / 'README.md').read_text())
        contract = json.loads((service / 'openapi.json').read_text())
        for path in ('generations', 'models', 'animations'):
            op = contract['paths'][f'/tripo/{path}']['post']
            with self.subTest(path=path):
                self.assertNotIn('409', op['responses'])
                self.assertNotIn('Idempotency-Key', [p['name'] for p in op.get('parameters', [])])
        self.assertLess(section.index('/tripo/generations'), section.index('/tripo/tasks'))
        self.assertNotIn('Idempotency-Key', section)
        request = json.loads(re.search(r"-d '(.*?)'", section)[1])
        schemas = contract['components']['schemas']
        OAS30Validator(schemas['TripoGenerationsRequest']).validate(request)
        self.assertEqual('v3.1-20260211', request['model'])
        self.assertTrue(request['prompt'])
        accepted, pending, completed = response_blocks(section)
        task_id = accepted['task_id']
        self.assertIn(f"TASK_ID='{task_id}'", section)
        self.assertEqual(task_id, pending['id'])
        self.assertEqual(task_id, completed['id'])
        self.assertEqual(task_id, completed['response']['task_id'])
        self.assertNotIn('finished_at', pending)
        self.assertTrue(completed['response']['success'])
        result = completed['response']['data'][0]
        OAS30Validator(schemas['TripoModel']).validate(result)
        self.assertTrue(result['model_url'].endswith('.glb'))

    def test_async_result_examples_keep_service_specific_nesting(self):
        rows = {
            "happyhorse": lambda value: value["response"]["data"][0]["video_url"],
            "acemusic": lambda value: value["response"]["data"][1]["audio_url"],
            "seedance": lambda value: value["response"]["data"]["content"]["video_url"],
            "minimax": lambda value: value["task"]["content"]["url"],
            "maestro": lambda value: value["response"]["data"]["variants"][0]["output_url"],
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
        for requirement in ("40%", "Google Gemini API Standard", "maximum-package Credits exchange rate",
                            "thinking tokens", "cache-read rate", "Tool-use prompt tokens",
                            "$4", "$20", "$0.20", "optional preview", "finalized bill"):
            self.assertIn(requirement, pricing)
        self.assertNotIn("native Generate Content is temporarily unavailable", guide)
        readme = (ROOT / "gemini/README.md").read_text()
        self.assertIn("gemini_generate_content_api_integration_guide.md#native-pricing", readme)
        self.assertIn("/v1beta", readme)
        self.assertIn("40%", readme)
        self.assertNotIn("70%", guide + readme)

    def test_native_image_guide_request_matches_gemini_generate_content(self):
        guide = (ROOT / "gemini/docs/gemini_generate_content_api_integration_guide.md").read_text()
        section = guide.split("## Generate or edit images with Nano Banana\n", 1)[1].split("\n## ", 1)[0]
        path = "/v1/models/{model}:generateContent"
        model, = re.findall(r"https://api\.acedata\.cloud/v1/models/([^:]+):generateContent", section)
        request = json.loads(re.search(r"--data '(.*?)'", section, re.S)[1])
        plugin = json.loads((ROOT / "coze/plugins/gemini.json").read_text())
        operation = plugin["paths"][path]["post"]
        model_parameter = next(parameter for parameter in operation["parameters"] if parameter["name"] == "model")
        OAS30Validator(model_parameter["schema"]).validate(model)
        OAS30Validator(operation["requestBody"]["content"]["application/json"]["schema"]).validate(request)
        self.assertEqual(request["generationConfig"]["responseModalities"], ["IMAGE"])
        self.assertTrue(request["contents"][0]["parts"][0]["text"])
        for field in ("inlineData", "mimeType", "thoughtSignature", "candidateCount"):
            self.assertIn(field, section)

    def test_magi_example_submits_the_quickstart_payload_and_polls_the_same_task(self):
        from magi import example

        section = quickstart((ROOT / 'magi/README.md').read_text())
        request = json.loads(re.search(r"-d '(.*?)'", section)[1])
        accepted, pending, completed = response_blocks(section)
        task_id = accepted['task_id']
        self.assertEqual(task_id, pending['id'])
        self.assertEqual(task_id, completed['id'])
        self.assertEqual(task_id, completed['response']['task_id'])
        self.assertNotIn('response', pending)
        result = completed['response']['data']
        for field in ('model', 'duration', 'ratio', 'resolution'):
            self.assertEqual(request[field], result[field])
        with patch.object(example, 'post', return_value=accepted) as post, redirect_stdout(StringIO()):
            with patch('sys.argv', ['example.py', 'generate', request['prompt']]):
                example.main()
            post.assert_called_once_with('videos', request)
        with patch.object(example, 'post', side_effect=[pending, completed]) as post, \
                patch.object(example.time, 'sleep'), redirect_stdout(StringIO()) as output:
            with patch('sys.argv', ['example.py', 'wait', task_id]):
                example.main()
            self.assertEqual(post.call_args_list, [call('tasks', {'action': 'retrieve', 'id': task_id})] * 2)
            self.assertEqual(output.getvalue().strip(), result['video_url'])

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

    def test_sonnet_55_documents_both_protocols_without_changing_messages_quickstart(self):
        text = (ROOT / "claude/README.md").read_text()
        section = text.split("## Claude Sonnet 5.5\n", 1)[1].split("\n## ", 1)[0]
        for requirement in ("`claude-sonnet-5-5`", "claude-chat-completions?lang=en",
                            "claude-messages?lang=en", "`model` and `messages`",
                            "`max_tokens`", "choices[0].message.content", "native thinking blocks",
                            "signatures", "adaptive thinking", "`claude-fable-5`"):
            self.assertIn(requirement, section)
        first_call = quickstart(text)
        request = json.loads(re.search(r"--data '(.*?)'", first_call, re.S)[1])
        response, = response_blocks(first_call)
        self.assertIn("https://api.acedata.cloud/v1/messages", first_call)
        self.assertEqual(request["model"], "claude-sonnet-5-5")
        self.assertEqual(request["model"], response["model"])
        self.assertGreater(request["max_tokens"], 0)
        self.assertTrue(request["messages"])
        self.assertTrue(response["content"][0]["text"])
        guide = (ROOT / "claude/docs/claude_chat_completions_api_integration_guide.md").read_text()
        basic = guide.split("## Basic Usage\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("`claude-sonnet-5-5`", basic)
        self.assertIn("`claude-fable-5` remains available", basic)

    def test_grok_video_pricing_keeps_chat_as_the_first_call(self):
        text = (ROOT / 'grok/README.md').read_text()
        first_call = quickstart(text)
        request = json.loads(re.search(r"--data '(.*?)'", first_call, re.S)[1])
        response, = response_blocks(first_call)
        self.assertIn('https://api.acedata.cloud/grok/chat/completions', first_call)
        self.assertEqual(request['model'], response['model'])
        self.assertTrue(request['messages'])
        self.assertTrue(response['choices'][0]['message']['content'])

        pricing = text.split('## Video pricing\n', 1)[1].split('\n## ', 1)[0]
        rows = re.findall(r'^\| `(grok-imagine-video[^`]+)`[^|]*\| ([^|]+) \| ([^|]+) \|$', pricing, re.M)
        self.assertEqual(rows, [
            ('grok-imagine-video-1.5-fast:reverse', '6–10 seconds', '0.77 Credits per video'),
            ('grok-imagine-video-1.5-fast:reverse', '11–20 seconds', '1.97 Credits per video'),
            ('grok-imagine-video-1.5-fast:reverse', '21–30 seconds', '3.06 Credits per video'),
            ('grok-imagine-video:reverse', '1–15 seconds', '0.126 Credits per output second'),
        ])
        self.assertIn('services/grok?tab=pricing&lang=en', pricing)
        for alias in ('grok-videos', 'grok-tasks'):
            self.assertIn(f'https://platform.acedata.cloud/documents/{alias}?lang=en', text)

    def test_seedance_defaults_and_billing_keep_same_task_quickstart(self):
        text = (ROOT / "seedance/README.md").read_text()
        guide = (ROOT / "seedance/docs/seedance_videos_generation_api_integration_guide.md").read_text()
        for content, title in ((text, "Defaults and billing estimates"), (guide, "Billing estimates")):
            section = content.split("## " + title + "\n", 1)[1].split("\n## ", 1)[0]
            with self.subTest(document=title):
                for requirement in ("`1080p`", "`720p`", "1.0 Pro and Pro Fast", "1.0 Lite and 1.5 Pro",
                                    "silent tier", "`frames / 24`", "only video references",
                                    "Image and audio references use the ordinary tier", "tab=pricing"):
                    self.assertIn(requirement, section)
        audio = next(line for line in guide.splitlines() if line.startswith("- `generate_audio`"))
        self.assertIn("1.5 Pro generates audio by default", audio)
        self.assertIn("`generate_audio: false`", audio)
        self.assertNotIn("Default `false`", audio)
        frames = next(line for line in guide.splitlines() if line.startswith("- `frames`"))
        self.assertIn("1.0 only", frames)
        self.assertIn("`29`–`289`", frames)
        first_call = quickstart(text)
        request = json.loads(re.search(r"--data '(.*?)'", first_call, re.S)[1])
        accepted, pending, completed = response_blocks(first_call)
        self.assertEqual(request, pending["request"])
        self.assertEqual(request, completed["request"])
        self.assertEqual(accepted["task_id"], pending["id"])
        self.assertEqual(pending["id"], completed["id"])
        self.assertEqual(completed["id"], completed["response"]["task_id"])
        self.assertIsNone(pending["finished_at"])
        self.assertTrue(completed["response"]["success"])

    def test_seedream_reference_charges_and_upper_bound_estimates_are_documented(self):
        for filename in ("seedream/README.md", "seedream/docs/seedream_images_generation_api_integration_guide.md"):
            text = (ROOT / filename).read_text()
            section = text.split("## Billing estimates and final usage\n", 1)[1].split("\n## ", 1)[0]
            with self.subTest(document=filename):
                for requirement in ("first reference image", "0.035 Credits", "0.53 Credits", "1.06 Credits",
                                    "0.265", "0.565", "0.74", "`1K`/`1.5K`", "`2K`", "17 outputs",
                                    "including the base", "Lite, 4.5 and 4.0", "sequential_image_generation_options.max_images",
                                    "15 input and output images combined", "successful output", "once", "tab=pricing"):
                    self.assertIn(requirement, section)
                seedream_55 = section.split("Seedream 5.5 charges ", 1)[1].split("\n\n", 1)[0]
                for requirement in ("0.226 Credits", "up to **2,610,000 pixels**", "0.400 Credits",
                                    "above that threshold within supported sizes", "Each input reference image",
                                    "0.087 Credits", "once per request"):
                    self.assertIn(requirement, seedream_55)
                flash = section.split("Seedream 5.0 Flash charges ", 1)[1].split("\n\n", 1)[0]
                for requirement in ("0.209 Credits", "per successful output", "input reference images are free",
                                    "For both models", "layer decomposition", "including the base image"):
                    self.assertIn(requirement, flash)
                for old_rate in ("0.34 Credits", "0.59 Credits", "0.13 Credits", "0.31 Credits",
                                 "0.03 Credits", "0.51 Credits", "1.02 Credits", "0.255", "0.54", "0.69"):
                    self.assertNotIn(old_rate, section)
        readme = (ROOT / "seedream/README.md").read_text()
        first_call = quickstart(readme)
        request = json.loads(re.search(r"--data '(.*?)'", first_call, re.S)[1])
        response, = response_blocks(first_call)
        self.assertEqual(request["model"], "doubao-seedream-5-5-261028")
        self.assertTrue(request["prompt"])
        self.assertTrue(response["data"][0]["image_url"])

    def test_serp_link_resolution_is_optional_and_preserves_unresolved_links(self):
        for filename in ("serp/README.md", "serp/docs/google_serp_api_integration_guide.md"):
            text = (ROOT / filename).read_text()
            with self.subTest(document=filename):
                for requirement in ("`resolve_links`", "optional boolean", "default `false`",
                                    '`"resolve_links": true`', "Google redirect URLs", "`link` fields",
                                    "destination webpage URLs", "in parallel", "2 seconds per page",
                                    "timed-out or unresolvable entries retain their original links"):
                    self.assertIn(requirement, text)
        readme = (ROOT / "serp/README.md").read_text()
        first_call = quickstart(readme)
        request = json.loads(re.search(r"--data '(.*?)'", first_call, re.S)[1])
        response, = response_blocks(first_call)
        self.assertTrue(request["query"])
        self.assertEqual(request["type"], "search")
        self.assertNotIn("model", request)
        self.assertNotIn("resolve_links", request)
        self.assertTrue(response["organic"][0]["link"])
        self.assertGreater(readme.index("## Resolve result links"), readme.index("### Response JSON"))

    def test_updated_service_guides_link_general_key_steps_and_canonical_references(self):
        rows = (
            ("claude/docs/claude_chat_completions_api_integration_guide.md", "claude-chat-completions"),
            ("seedance/docs/seedance_videos_generation_api_integration_guide.md", "seedance-videos"),
            ("seedream/docs/seedream_images_generation_api_integration_guide.md", "seedream-images"),
            ("serp/docs/google_serp_api_integration_guide.md", "serp-google"),
            ("wan/docs/wan_videos_generation_api_integration_guide.md", "wan-videos"),
            ("wan/docs/wan_tasks_api_integration_guide.md", "wan-tasks"),
        )
        for filename, alias in rows:
            text = (ROOT / filename).read_text()
            with self.subTest(document=filename):
                self.assertIn("../README.md#get-an-api-key", text)
                self.assertIn(f"platform.acedata.cloud/documents/{alias}?lang=en", text)
                self.assertIn("platform-credential-create?lang=en", text)
                self.assertNotIn("docs.acedata.cloud", text)
                self.assertNotIn('"Acquire"', text)
                self.assertNotIn("create-api-key-en.png", text)

    def test_nano_banana_models_sizes_and_successful_image_pricing(self):
        for filename, title in (
            ("nanobanana/README.md", "Nano Banana 3: models, sizes and pricing"),
            ("nanobanana/docs/nano_banana_images_api_integration_guide.md", "Models, sizes and pricing"),
        ):
            text = (ROOT / filename).read_text()
            section = text.split(f"## {title}\n", 1)[1].split("\n## ", 1)[0]
            with self.subTest(document=filename):
                for requirement in ("`nano-banana-3`", "`nano-banana-2.1`", "`nano-banana-pro`",
                                    "`nano-banana:official`", "`nano-banana-2-lite:official`",
                                    "`nano-banana-2:official`", "`nano-banana-pro:official`",
                                    "`1K`", "`2K`", "`4K`", "`8K`", "1024 × 1024", "2048 × 2048",
                                    "4096 × 4096", "8192 × 8192", "Only `nano-banana-3` supports `8K`",
                                    "`21:9`", "`5:4`", "`4:5`", "`1:4`", "`4:1`", "`1:8`", "`8:1`",
                                    "| `nano-banana-2` | 0.28 Credits | 0.33 Credits | Not supported |",
                                    "| `nano-banana-3` | 0.28 Credits | 0.44 Credits | 0.71 Credits |",
                                    "1–4", "default 1", "successfully returned images are billed",
                                    "Omitting `model` still selects `nano-banana`"):
                    self.assertIn(requirement, section)
                self.assertIn("platform-credential-create?lang=en", text)
                self.assertNotIn("docs.acedata.cloud", text)

    def test_nano_banana_transparency_and_layer_procedures(self):
        title = "Nano Banana 3: transparent backgrounds and layers"
        for filename in ("nanobanana/README.md", "nanobanana/docs/nano_banana_images_api_integration_guide.md"):
            text = (ROOT / filename).read_text()
            section = text.split(f"## {title}\n", 1)[1].split("\n## ", 1)[0]
            with self.subTest(document=filename):
                for requirement in ('only by `nano-banana-3`', '`background: "transparent"`',
                                    'PNG', 'Alpha channel', '`auto`', '`opaque`',
                                    '`layers: true` (default `false`)', '`count: 1`',
                                    'not `transparent`', 'ascending `z_index`', '`z_index: 0`',
                                    'opaque base', 'obscured areas filled in', 'transparent foregrounds',
                                    'same canvas', 'once at the selected resolution', 'not per layer',
                                    'query the same task to completion'):
                    self.assertIn(requirement, section)
                self.assertGreater(text.index(f"## {title}"), text.index("### Response JSON"))
        guide = (ROOT / "nanobanana/docs/nano_banana_images_api_integration_guide.md").read_text()
        layers = guide.split(f"## {title}\n", 1)[1].split("\n## ", 1)[0]
        request, = response_blocks(layers)
        self.assertEqual(request["model"], "nano-banana-3")
        self.assertEqual(request["action"], "edit")
        self.assertTrue(request["image_urls"])
        self.assertTrue(request["prompt"])
        self.assertEqual(request["resolution"], "1K")
        self.assertIs(request["layers"], True)
        self.assertEqual(request["count"], 1)
        self.assertNotIn("background", request)
        self.assertIn("Save all returned layers, not just `data[0].image_url`", layers)
        self.assertIn("| `nano-banana-3` | 1K, 2K, 4K, 8K |", guide)
        for model in ("nano-banana-2", "nano-banana-2.1", "nano-banana-pro"):
            self.assertIn(f"| `{model}` | 1K, 2K, 4K |", guide)

    def test_nano_banana_quickstarts_keep_recorded_results_after_each_request(self):
        readme = (ROOT / "nanobanana/README.md").read_text()
        section = quickstart(readme)
        request = json.loads(re.search(r"--data '(.*?)'", section, re.S)[1])
        response, = response_blocks(section)
        self.assertEqual(request["action"], "generate")
        self.assertEqual(request["model"], "nano-banana-pro")
        self.assertEqual(request["count"], 1)
        self.assertEqual(response["data"][0]["prompt"], request["prompt"])
        self.assertEqual(response["task_id"], "70e6931b-6e34-43db-9e36-8765e2809d04")
        self.assertEqual(response["trace_id"], "60df8d38-f265-4986-aec7-75c9220bced2")
        self.assertEqual(response["data"][0]["image_url"], "https://cdn.acedata.cloud/assets/examples/nanobanana/1d0160b4-93f9-4229-8926-ea9ef0bed336-34b3dc2195e8.png")
        self.assertIn("get-api-key-en.png", readme)
        self.assertNotIn("$t(", readme)
        guide = (ROOT / "nanobanana/docs/nano_banana_images_api_integration_guide.md").read_text()
        generation = guide.split("## Quick Start: Generate Image (`action=generate`)\n", 1)[1].split("\n## ", 1)[0]
        blocks = re.findall(r"```(bash|python|json)\n(.*?)\n```", generation, re.S)
        self.assertEqual([kind for kind, _ in blocks], ["bash", "json", "python", "json"])
        self.assertEqual(response_blocks(generation), [response, response])
        for kind, body in blocks:
            if kind in {"bash", "python"}:
                self.assertIn('"model": "nano-banana-pro"', body)
                self.assertIn('"action": "generate"', body)
        self.assertIn("../README.md#get-an-api-key", guide)
        self.assertIn("platform.acedata.cloud/documents/nano-banana-images?lang=en", guide)
        self.assertNotIn("click Acquire", guide)
        self.assertNotIn("xxxxxxxx-xxxx", guide)
        self.assertIn("query the same task until its final response is available", guide)
        self.assertIn("Do not submit another generation to check progress", guide)
        editing = guide.split("## Edit Image (`action=edit`)\n", 1)[1].split("\n## ", 1)[0]
        edit_request = json.loads(re.search(r"-d '(.*?)'", editing, re.S)[1])
        self.assertEqual(edit_request["model"], "nano-banana")
        self.assertEqual(edit_request["action"], "edit")
        self.assertTrue(edit_request["image_urls"])
        edit_response, = response_blocks(editing)
        self.assertEqual(edit_response["data"][0]["prompt"], edit_request["prompt"])

    def test_veo_lite_quickstart_keeps_same_task_and_current_generation_schema(self):
        text = (ROOT / 'veo/README.md').read_text()
        section = quickstart(text)
        request = json.loads(re.search(r"--data '(.*?)'", section, re.S)[1])
        accepted, pending, completed = response_blocks(section)
        self.assertEqual(request['model'], 'veo31-lite')
        self.assertEqual(request['resolution'], '720p')
        self.assertEqual(request, pending['request'])
        self.assertEqual(request, completed['request'])
        self.assertEqual(accepted['task_id'], pending['id'])
        self.assertEqual(pending['id'], completed['id'])
        self.assertEqual(completed['id'], completed['response']['task_id'])
        self.assertIsNone(pending['finished_at'])
        self.assertTrue(completed['response']['success'])
        self.assertTrue(completed['response']['data'][0]['video_url'])
        contract = json.loads((ROOT / 'coze/plugins/veo.json').read_text())
        schema = contract['paths']['/veo/videos']['post']['requestBody']['content']['application/json']['schema']
        OAS30Validator(schema).validate(request)
        guide = (ROOT / 'veo/docs/veo_videos_generation_api_integration_guide.md').read_text()
        self.assertIn('not a new verification of Lite', guide)
        for content in (text, guide):
            self.assertIn('0.90 Credits', content)
            self.assertIn('0.72 Credits', content)
            self.assertIn('7.64 Credits', content)
            self.assertIn('8-second', content)
            self.assertIn('platform-credential-create?lang=en', content)
            self.assertNotIn('veo2', content)
            self.assertNotIn('class=', content)
            for private_path in ('/veo/upsample', '/veo/extend', '/veo/reshoot', '/veo/objects'):
                self.assertNotIn(private_path, content)

    def test_omni_12_procedures_keep_model_specific_editing_and_billing(self):
        text = (ROOT / 'gemini/README.md').read_text()
        section = text.split('## Omni 1.2 Flash video generation\n', 1)[1].split('\n## ', 1)[0]
        for requirement in ('omni-1.2-flash', 'omni-flash', '/gemini/videos', '/gemini/tasks',
                            'response.data[0].video_url', '3–15 seconds', '3–10 seconds', '1–10 images',
                            '0.40 Credits', '0.65 Credits', '1.30 Credits', '1.95 Credits',
                            'omit `image_urls` and `duration`', 'not a recorded Omni 1.2 result'):
            self.assertIn(requirement, section)
        self.assertGreater(text.index('## Omni 1.2 Flash video generation'), text.index('### Response JSON'))

    def test_wan_happywan_quickstart_reuses_recorded_result_and_same_task(self):
        text = (ROOT / "wan/README.md").read_text()
        section = quickstart(text)
        request = json.loads(re.search(r"--data '(.*?)'", section, re.S)[1])
        accepted, pending, completed = response_blocks(section)
        guide = (ROOT / "wan/docs/wan_videos_generation_api_integration_guide.md").read_text()
        recorded_request, recorded_response = response_blocks(
            guide.split("## Recorded result\n", 1)[1].split("\n## ", 1)[0])
        self.assertEqual(request, recorded_request)
        self.assertEqual(request, pending["request"])
        self.assertEqual(request, completed["request"])
        self.assertEqual(request["model"], "happywan")
        self.assertEqual(request["resolution"], "480P")
        self.assertEqual(request["duration"], 2)
        self.assertIs(request["async"], True)
        self.assertEqual(accepted["task_id"], pending["id"])
        self.assertEqual(pending["id"], completed["id"])
        self.assertIsNone(pending["finished_at"])
        self.assertGreater(completed["finished_at"], completed["created_at"])
        self.assertEqual(completed["response"], {**recorded_response, "task_id": completed["id"]})
        self.assertEqual(recorded_response["task_id"], "c1276010-c9f6-4169-9549-97cca03fb57e")
        self.assertTrue(completed["response"]["success"])
        self.assertEqual(completed["response"]["data"]["model"], request["model"])
        self.assertEqual(completed["response"]["usage"]["billable_video_seconds"], 2)
        self.assertIn("response.data.video_url", section)
        self.assertNotIn("media.example.com", section)
        self.assertIn('"action":"retrieve","id":"TASK_ID"', section)
        self.assertIn("not a new live verification", section)
        self.assertIn("get-api-key-en.png", text)
        self.assertIn("platform-credential-create?lang=en", text)
        self.assertNotIn("wan-videos-integration", text)
        self.assertGreater(text.index("## HappyWan Standard: parameters and workflows"),
                           text.index("### Completed response JSON"))
        self.assertGreater(text.index("## Models and billing"), text.index("### Completed response JSON"))
        snapshot = json.loads((ROOT / "coze/catalog/public-snapshot.json").read_text())
        service = next(row for row in snapshot["services"] if row["alias"] == "wan")
        self.assertTrue(all(row["public_document"] for row in service["operations"]))
        contract = json.loads((ROOT / "coze/plugins/wan.json").read_text())
        create = contract["paths"]["/wan/videos"]["post"]
        OAS30Validator(create["requestBody"]["content"]["application/json"]["schema"]).validate(request)
        OAS30Validator(create["responses"]["200"]["content"]["application/json"]["schema"]).validate(completed["response"])
        task = contract["paths"]["/wan/tasks"]["post"]["responses"]["200"]["content"]["application/json"]["schema"]
        for result in (pending, completed):
            OAS30Validator(task).validate(result)

    def test_wan_happywan_limits_and_procedures_preserve_legacy_models(self):
        contract = json.loads((ROOT / "coze/plugins/wan.json").read_text())
        schema = contract["paths"]["/wan/videos"]["post"]["requestBody"]["content"]["application/json"]["schema"]
        validator = OAS30Validator(schema)
        base = {"model": "happywan", "prompt": "Original video", "async": True}
        for duration in (-1, 2, 45):
            validator.validate({**base, "duration": duration, "ratio": "21:9"})
        for mode in ("auto", "reference", "edit", "extend"):
            validator.validate({**base, "reference_task_type": mode, "ratio": "adaptive",
                                "duration": -1, "output_format": "mov", "return_last_frame": True,
                                "media": [{"type": "reference_video", "url": "https://example.com/video.mp4"}]})
        media = [{"type": kind, "url": "https://example.com/input"}
                 for kind, count in (("reference_image", 50), ("reference_video", 10), ("reference_audio", 10))
                 for _ in range(count)]
        validator.validate({"model": "happywan", "media": media})
        validator.validate({**base, "prompt": "a" * 25000})
        invalid = [
            {**base, "duration": value} for value in (0, 1, 46, 2.5)
        ] + [
            {}, {"model": "happywan"}, {"model": "happywan", "prompt": "", "media": []},
            {**base, "seed": 1}, {**base, "prompt": "a" * 25001},
            {**base, "media": media + media[:1]}, {**base, "output_format": "webm"},
            *({**base, "media": [{"type": kind, "url": "https://example.com/input"}]}
              for kind in ("file", "link")),
            {**base, "media": [{"type": "reference_image"}]},
            {**base, "model": "wan3.0-video", "duration": 31},
            {**base, "model": "wan3.0-video", "ratio": "21:9"},
        ]
        for request in invalid:
            with self.subTest(invalid=request), self.assertRaises(ValidationError):
                validator.validate(request)
        validator.validate({**base, "model": "wan3.0-video", "duration": 30})
        aliases = {"wan2.6-t2v", "wan2.6-i2v", "wan2.6-i2v-flash", "wan2.6-r2v", "wan3.0-video"}
        self.assertTrue(aliases <= set(schema["properties"]["model"]["enum"]))
        for filename in ("wan/README.md", "wan/docs/wan_videos_generation_api_integration_guide.md"):
            text = (ROOT / filename).read_text()
            with self.subTest(document=filename):
                for requirement in ('25,000', '50 `reference_image`', '10 `reference_video`',
                                    '10 `reference_audio`', '45 seconds', 'separate requests',
                                    '`reference_task_type: "edit"`', '`reference_task_type: "extend"`',
                                    '`ratio: "adaptive"`', '`duration: -1`', 'before or after',
                                    '`response.data.last_frame_url`', 'billable_video_seconds',
                                    '$0.05/second', '$0.10/second', '$0.20/second', '$0.25',
                                    '45-second output upper bound', 'tab=pricing&lang=en'):
                    self.assertIn(requirement, text)

    def test_model_specific_task_states_and_seedance_output_variants_are_documented(self):
        maestro = quickstart((ROOT / "maestro/README.md").read_text())
        _, pending, completed = response_blocks(maestro)
        self.assertEqual(pending["status"], "producing")
        self.assertNotIn("type", pending)
        seedance = quickstart((ROOT / "seedance/README.md").read_text())
        self.assertIn("response.data.content?.video_url ?? response.data.video_url", seedance)
