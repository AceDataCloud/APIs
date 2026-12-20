"""The APIs monorepo is the only source of standalone API repository writes."""
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]


class MirrorOwnershipTests(unittest.TestCase):
    def test_mirrors_run_after_merge_and_have_no_second_schedule(self):
        path = ROOT / ".github/workflows/sync-to-repos.yml"
        data = yaml.safe_load(path.read_text())
        triggers = data.get("on", data.get(True))
        self.assertEqual(triggers["push"]["branches"], ["main"])
        self.assertNotIn("schedule", triggers)
        self.assertNotIn("repository_dispatch", triggers)
        self.assertIn("--delete", path.read_text())
        self.assertIn("sync.yaml", path.read_text())

    def test_public_readmes_use_platform_docs_and_illustrated_key_steps(self):
        mappings = yaml.safe_load((ROOT / "sync.yaml").read_text())["mappings"]
        paths = [ROOT / "README.md"] + [
            ROOT / directory / "README.md"
            for directory in mappings
            if directory not in {"sora", "face", "digitalhuman"}
        ]
        for path in paths:
            with self.subTest(readme=path.relative_to(ROOT)):
                text = path.read_text()
                self.assertNotIn("docs.acedata.cloud", text)
                self.assertIn("get-api-key-en.png", text)
                self.assertNotIn("create-api-key-en.png", text)
                self.assertIn("platform.acedata.cloud/console/applications", text)

    def test_private_digitalhuman_has_no_public_quickstart(self):
        text = (ROOT / "digitalhuman/README.md").read_text()
        self.assertIn("private", text)
        self.assertIn("not available", text)
        self.assertNotIn("## Quickstart", text)
        self.assertNotIn("curl", text)
        self.assertNotIn("api.acedata.cloud", text)
        self.assertNotIn("/documents/digitalhuman", text)
        self.assertNotIn("/services/digitalhuman", text)
        index = (ROOT / "README.md").read_text()
        row, = [line for line in index.splitlines() if "`digitalhuman/`" in line]
        self.assertIn("Private; historical reference only", row)
        self.assertNotIn("quickstart", row.lower())

    def test_music_onboarding_keeps_short_key_steps_and_help_links(self):
        for service in ("acemusic", "suno"):
            text = (ROOT / service / "README.md").read_text()
            section = text.split("## Get an API key\n", 1)[1].split("## Quickstart", 1)[0]
            with self.subTest(service=service):
                self.assertIn("copy button marked **1**", section)
                self.assertIn("get-api-key-en.png", section)
                self.assertIn("platform-credential-create?lang=en", section)
                self.assertNotIn("Confirm access", section)
                self.assertNotIn("task-query access", section)
                self.assertNotIn("Create", section)
                self.assertIn("## Troubleshooting", text)

    def test_coze_custom_models_keep_protocol_specific_urls_and_key_choices(self):
        text = (ROOT / "coze/README.md").read_text()
        section = text.split("## Native model-provider status\n", 1)[1].split("## Developer catalog", 1)[0]
        self.assertIn("Model list → Add custom model → Custom integration", section)
        for protocol, base, alias in (
            ("OpenAI Chat Completions", "https://api.acedata.cloud/v1", "coze-chat-integration"),
            ("OpenAI Responses", "https://api.acedata.cloud/v1", "coze-responses-integration"),
            ("Anthropic Messages", "https://api.acedata.cloud", "coze-messages-integration"),
        ):
            self.assertIn(f"| {protocol} | `{base}` |", section)
            self.assertIn(f"/documents/{alias}?lang=en", section)
        for requirement in ("General application key works directly", "optional Coding Plan key",
                            "same client", "does not fall back", "connection test",
                            "streaming and tool handling separately", "separate from installing service plugins"):
            self.assertIn(requirement, section)

    def test_hidden_image_series_guide_is_not_linked_as_a_public_entry(self):
        paths = [ROOT / "README.md", ROOT / "openai/README.md"]
        paths.extend((ROOT / "openai/docs").glob("*.md"))
        for path in paths:
            with self.subTest(guide=path.relative_to(ROOT)):
                self.assertNotIn("/documents/gpt-image-2-6-api", path.read_text())
        readme = (ROOT / "openai/README.md").read_text()
        self.assertIn("/openai/images/generations", readme)
        self.assertIn("/openai/images/edits", readme)
        self.assertIn('"model": "gpt-image-2.6-flare"', readme)

    def test_no_legacy_agent_dispatch_listener_remains(self):
        self.assertFalse((ROOT / ".github/workflows/sync-from-docs.yml").exists())

    def test_trial_concurrency_guidance_is_in_public_mirror_readmes(self):
        mappings = yaml.safe_load((ROOT / "sync.yaml").read_text())["mappings"]
        paths = [ROOT / "README.md"] + [
            ROOT / directory / "README.md"
            for directory in mappings
            if directory not in {"sora", "face", "digitalhuman"}
        ]
        for path in paths:
            with self.subTest(readme=path.relative_to(ROOT)):
                text = path.read_text()
                guidance = text.split("## Trial account concurrency\n\n", 1)[1].split("\n## ", 1)[0]
                for requirement in (
                    "neither a successful paid top-up nor an administrator's manual credit addition",
                    "one billable request at a time across the entire account",
                    "shared by all API keys and services",
                    "Rewards, redemption cards and transferred credits do not count as paid top-ups",
                    "removes this trial restriction; balance and key usage-limit checks still apply",
                    "429 too_many_requests",
                    "Wait for the active request's final result",
                    "Free task polling remains available",
                    "acceptance or a task ID is not completion",
                    "keep querying the same task",
                    "disconnect or proxy timeout does not mean execution stopped",
                    "contact support with `trace_id`",
                    "changes neither trial API availability nor pricing",
                    "fees are settled after execution based on actual usage",
                ):
                    self.assertIn(requirement, guidance)

    def test_trial_guidance_distinguishes_claiming_and_creating_cards(self):
        text = (ROOT / 'README.md').read_text()
        guidance = text.split('## Trial account concurrency\n', 1)[1].split('\n## ', 1)[0]
        for requirement in (
            "adds the card's stated entitlement without lifting the trial concurrency limit",
            "an application's transferable balance",
            'made a successful paid top-up',
            'received a manual credit addition from an administrator',
            'redeemed an administrator-issued recharge card (including past redemptions)',
            'claimed a personal gift card whose funding the platform verified at issuance',
            'Initial trial credits and credits from unverified legacy personal gift cards can be spent but cannot be gifted',
        ):
            self.assertIn(requirement, guidance)

    def test_public_billing_distinguishes_reservations_from_final_charges(self):
        openai = (ROOT / 'openai/README.md').read_text()
        billing = openai.split('## Chat and Responses Billing\n', 1)[1].split('\n## ', 1)[0]
        self.assertIn('reserve 0.1 Credits before execution', billing)
        self.assertIn("billed for the selected model's input, output, and cache usage", billing)

        magi = (ROOT / 'magi/README.md').read_text()
        billing = magi.split('## Delivery and billing\n', 1)[1].split('\n## ', 1)[0]
        self.assertIn('`POST /magi/videos` reserves 6 Credits', billing)
        self.assertIn('0.88 Credits per output second, and task queries are free', billing)

    def test_trial_limit_does_not_redefine_realtime_billing(self):
        for path in (ROOT / "README.md", ROOT / "openai/README.md"):
            with self.subTest(readme=path.relative_to(ROOT)):
                self.assertIn(
                    "Realtime connection authentication does not occupy this ordinary-request slot "
                    "and retains its existing per-turn billing",
                    path.read_text(),
                )
        self.assertIn("read-only user flag `has_recharged`", (ROOT / "README.md").read_text())
        self.assertIn("it is not a request parameter", (ROOT / "README.md").read_text())
        self.assertNotIn("No Rate Limits", (ROOT / "openai/README.md").read_text())

    def test_suno_replacement_guide_uses_local_lyrics_and_checks_audio(self):
        import json
        text = (ROOT / 'suno/docs/suno_audios_generation_api_integration_guide.md').read_text()
        section = text.split('## Replace Section\n', 1)[1].split('\n## ', 1)[0]
        request = json.loads(section.split('```json\n', 1)[1].split('\n```', 1)[0])
        self.assertEqual('replace_section', request['action'])
        self.assertEqual('YOUR_COMPLETED_AUDIO_ID', request['audio_id'])
        self.assertEqual(request['lyric'], request['prompt'])
        self.assertEqual('full_song', request['replace_section_result_mode'])
        self.assertTrue(request['async'])
        self.assertLess(request['replace_section_start'], request['replace_section_end'])
        self.assertNotIn('"success":', section)
        for requirement in ('response.data', 'Listen to both', 'not an audio transcript',
                            'does not mean equal length', 'recheck its duration and interval',
                            'already concatenated', 'cannot lock replacement length'):
            self.assertIn(requirement, section)
        for filename, fee in (
            ('suno_audios_generation_api_integration_guide.md', '0.56 Credits'),
            ('suno_lyrics_generation_api_integration_guide.md', '0.08 Credits'),
            ('suno_voices_api_integration_guide.md', '0.15 Credits'),
        ):
            guide = (ROOT / 'suno/docs' / filename).read_text()
            self.assertIn(fee, guide)
            self.assertIn('failed requests are not charged', guide)


if __name__ == "__main__":
    unittest.main()
