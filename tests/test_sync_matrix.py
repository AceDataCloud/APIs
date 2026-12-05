"""Mirror selection must handle hyphenated service names and mapping-only updates."""

import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sync_matrix", ROOT / "scripts/sync_matrix.py")
sync_matrix = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync_matrix)


class SyncMatrixTests(unittest.TestCase):
    def setUp(self):
        self.mappings = {
            "suno": {"repo": "AceDataCloud/SunoAPI", "exclude": [".github"]},
            "qwen-image": {"repo": "AceDataCloud/QwenImageAPI", "create_missing": True},
        }

    def test_hyphenated_directory_is_selected(self):
        matrix = sync_matrix.build_matrix(self.mappings, ["qwen-image/README.md"])
        self.assertEqual([row["dir"] for row in matrix], ["qwen-image"])
        self.assertTrue(matrix[0]["create_missing"])
        self.assertEqual(matrix[0]["exclude"], [])

    def test_mapping_only_change_resynchronizes_metadata_and_files(self):
        self.mappings["suno"]["metadata"] = {"description": "Suno API"}
        matrix = sync_matrix.build_matrix(self.mappings, ["sync.yaml"])
        self.assertEqual([row["dir"] for row in matrix], list(self.mappings))
        self.assertEqual(matrix[0]["exclude"], [".github"])
        self.assertFalse(matrix[0]["create_missing"])
        self.assertEqual(matrix[0]["metadata"], {"description": "Suno API"})
        self.assertIsNone(matrix[1]["metadata"])

    def test_metadata_publisher_change_resynchronizes_all_mirrors(self):
        matrix = sync_matrix.build_matrix(self.mappings, ["scripts/sync_repository_metadata.py"])
        self.assertEqual([row["dir"] for row in matrix], list(self.mappings))

    def test_workflow_maintenance_leaves_unaffected_mirrors_alone(self):
        changed = [".github/workflows/sync-to-repos.yml", "scripts/sync_matrix.py"]
        self.assertEqual(sync_matrix.build_matrix(self.mappings, changed), [])
        changed.append("qwen-image/README.md")
        self.assertEqual([row["dir"] for row in sync_matrix.build_matrix(self.mappings, changed)], ["qwen-image"])

    def test_every_public_mapping_has_valid_reviewed_metadata(self):
        mappings = sync_matrix.load_mappings(ROOT / "sync.yaml")
        self.assertTrue(all(config.get("metadata") for config in mappings.values()))

    def test_private_digitalhuman_is_not_provisioned_or_promoted_as_public(self):
        mappings = sync_matrix.load_mappings(ROOT / "sync.yaml")
        config = mappings["digitalhuman"]
        self.assertFalse(config.get("create_missing", False))
        self.assertIn("private", config["metadata"]["description"])
        self.assertIn("Historical reference only", config["metadata"]["description"])
        self.assertNotIn("/services/digitalhuman", config["metadata"]["homepage"])
        matrix = sync_matrix.build_matrix(mappings, ["digitalhuman/README.md"])
        row, = matrix
        self.assertEqual(row["dir"], "digitalhuman")
        self.assertFalse(row["create_missing"])

    def test_legacy_flag_and_non_platform_homepages_are_rejected(self):
        import yaml

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sync.yaml"
            for metadata in [
                True,
                {"description": "Suno API", "homepage": "https://docs.acedata.cloud/suno", "topics": ["suno"]},
                {"description": "Suno API", "homepage": "https://platform.acedata.cloud/service/suno", "topics": ["suno"]},
            ]:
                path.write_text(yaml.safe_dump({"mappings": {"suno": {"repo": "AceDataCloud/SunoAPI", "metadata": metadata}}}))
                with self.assertRaises(ValueError):
                    sync_matrix.load_mappings(path)

    def test_all_changed_directories_from_push_diff_are_included_once(self):
        matrix = sync_matrix.build_matrix(
            self.mappings, ["suno/README.md", "qwen-image/docs/images.md", "suno/docs/tasks.md"]
        )
        self.assertEqual([row["dir"] for row in matrix], ["suno", "qwen-image"])
        self.assertEqual(sync_matrix.build_matrix(self.mappings, ["README.md"]), [])

    def test_yaml_excludes_and_names_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sync.yaml"
            path.write_text("mappings:\n  qwen-image:\n    repo: AceDataCloud/QwenImageAPI\n    exclude: ['.github', 'docs/private notes']\n")
            mappings = sync_matrix.load_mappings(path)
            self.assertEqual(mappings["qwen-image"]["exclude"], [".github", "docs/private notes"])
            path.write_text("mappings:\n  ../invalid:\n    repo: AceDataCloud/QwenImageAPI\n")
            with self.assertRaises(ValueError):
                sync_matrix.load_mappings(path)
