"""Offline synthetic tests for exact source-intake tree verification."""
import copy
import unittest

from verify_source_intake_tree import verify

SOURCE_COMMIT = "a" * 40
DESTINATION_COMMIT = "b" * 40
SOURCE_BLOB = "c" * 40
DESTINATION_BLOB = "d" * 40

MANIFEST = {
    "source": {"commit": SOURCE_COMMIT, "project_root": "source/project"},
    "destination": {"root": "Pisowifi/"},
    "runtime": [
        {
            "path": "etc/config/app",
            "source_git_blob": SOURCE_BLOB,
            "destination_git_blob": DESTINATION_BLOB,
            "git_mode": "100644",
        }
    ],
}

SOURCE_TREE = {
    "commit_sha": SOURCE_COMMIT,
    "requested_ref": SOURCE_COMMIT,
    "truncated": False,
    "tree": [
        {
            "path": "source/project/etc/config/app",
            "mode": "100644",
            "type": "blob",
            "sha": SOURCE_BLOB,
        }
    ],
}

DESTINATION_TREE = {
    "commit_sha": DESTINATION_COMMIT,
    "requested_ref": DESTINATION_COMMIT,
    "truncated": False,
    "tree": [
        {
            "path": "Pisowifi/etc/config/app",
            "mode": "100644",
            "type": "blob",
            "sha": DESTINATION_BLOB,
        }
    ],
}


class SourceIntakeTreeTests(unittest.TestCase):
    def test_exact_blob_and_mode_match(self):
        summary, errors = verify(
            copy.deepcopy(MANIFEST),
            copy.deepcopy(SOURCE_TREE),
            copy.deepcopy(DESTINATION_TREE),
            DESTINATION_COMMIT,
        )
        self.assertEqual(errors, [])
        self.assertEqual(summary["runtime_rows"], 1)
        self.assertEqual(summary["source_blob_matches"], 1)
        self.assertEqual(summary["destination_blob_matches"], 1)
        self.assertEqual(summary["mode_matches"], 1)

    def test_source_blob_mismatch_is_reported(self):
        tree = copy.deepcopy(SOURCE_TREE)
        tree["tree"][0]["sha"] = "e" * 40
        _, errors = verify(
            copy.deepcopy(MANIFEST), tree, copy.deepcopy(DESTINATION_TREE), DESTINATION_COMMIT
        )
        self.assertTrue(any("SOURCE_BLOB_MISMATCH" in error for error in errors))

    def test_destination_missing_is_reported(self):
        tree = copy.deepcopy(DESTINATION_TREE)
        tree["tree"] = []
        _, errors = verify(
            copy.deepcopy(MANIFEST), copy.deepcopy(SOURCE_TREE), tree, DESTINATION_COMMIT
        )
        self.assertTrue(any("DESTINATION_MISSING" in error for error in errors))

    def test_mode_mismatch_is_reported(self):
        tree = copy.deepcopy(DESTINATION_TREE)
        tree["tree"][0]["mode"] = "100755"
        _, errors = verify(
            copy.deepcopy(MANIFEST), copy.deepcopy(SOURCE_TREE), tree, DESTINATION_COMMIT
        )
        self.assertTrue(any("MODE_MISMATCH" in error for error in errors))

    def test_truncated_tree_is_blocked(self):
        tree = copy.deepcopy(SOURCE_TREE)
        tree["truncated"] = True
        _, errors = verify(
            copy.deepcopy(MANIFEST), tree, copy.deepcopy(DESTINATION_TREE), DESTINATION_COMMIT
        )
        self.assertTrue(any("truncated=false" in error for error in errors))

    def test_source_snapshot_must_match_manifest_pin(self):
        tree = copy.deepcopy(SOURCE_TREE)
        tree["commit_sha"] = "f" * 40
        tree["requested_ref"] = "f" * 40
        _, errors = verify(
            copy.deepcopy(MANIFEST), tree, copy.deepcopy(DESTINATION_TREE), DESTINATION_COMMIT
        )
        self.assertTrue(any("source snapshot commit mismatch" in error for error in errors))

    def test_destination_snapshot_must_match_requested_candidate(self):
        tree = copy.deepcopy(DESTINATION_TREE)
        tree["commit_sha"] = "f" * 40
        tree["requested_ref"] = "f" * 40
        _, errors = verify(
            copy.deepcopy(MANIFEST), copy.deepcopy(SOURCE_TREE), tree, DESTINATION_COMMIT
        )
        self.assertTrue(any("destination snapshot commit mismatch" in error for error in errors))

    def test_unsafe_manifest_path_is_rejected(self):
        manifest = copy.deepcopy(MANIFEST)
        manifest["runtime"][0]["path"] = "../outside"
        _, errors = verify(
            manifest,
            copy.deepcopy(SOURCE_TREE),
            copy.deepcopy(DESTINATION_TREE),
            DESTINATION_COMMIT,
        )
        self.assertTrue(any("unsafe or invalid relative path" in error for error in errors))

    def test_duplicate_runtime_path_is_rejected(self):
        manifest = copy.deepcopy(MANIFEST)
        manifest["runtime"].append(copy.deepcopy(manifest["runtime"][0]))
        _, errors = verify(
            manifest,
            copy.deepcopy(SOURCE_TREE),
            copy.deepcopy(DESTINATION_TREE),
            DESTINATION_COMMIT,
        )
        self.assertTrue(any("duplicate runtime path" in error for error in errors))

    def test_duplicate_tree_blob_path_is_rejected(self):
        tree = copy.deepcopy(SOURCE_TREE)
        tree["tree"].append(copy.deepcopy(tree["tree"][0]))
        _, errors = verify(
            copy.deepcopy(MANIFEST), tree, copy.deepcopy(DESTINATION_TREE), DESTINATION_COMMIT
        )
        self.assertTrue(any("duplicate blob path" in error for error in errors))

    def test_invalid_recorded_blob_is_rejected(self):
        manifest = copy.deepcopy(MANIFEST)
        manifest["runtime"][0]["source_git_blob"] = "not-a-sha"
        _, errors = verify(
            manifest,
            copy.deepcopy(SOURCE_TREE),
            copy.deepcopy(DESTINATION_TREE),
            DESTINATION_COMMIT,
        )
        self.assertTrue(any("invalid recorded blob SHA" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
