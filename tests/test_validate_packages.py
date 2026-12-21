"""Unit tests for the dependency-free production package validator."""
import unittest
from pathlib import Path

from tools.validate_packages import validate_package


def valid_package():
    scenes = [
        {"title": f"Scene {i}", "narration": f"Sentence group {i} explains the story clearly."}
        for i in range(1, 7)
    ]
    narration = " ".join(scene["narration"] for scene in scenes)
    narration += " " + ("This additional sentence supplies enough words for the minimum narration requirement. " * 18)
    scenes[-1]["narration"] += " " + ("This additional sentence supplies enough words for the minimum narration requirement. " * 18)
    narration = " ".join(scene["narration"] for scene in scenes)
    return {
        "title": "Example story",
        "category": "Example category",
        "narration": narration,
        "scenes": scenes,
        "sources": [{"name": "Primary source", "url": "https://example.com/source"}],
        "verified_at": "2026-12-21T12:00:00+00:00",
    }


class ValidatePackageTests(unittest.TestCase):
    def setUp(self):
        self.path = Path("2026-12-21-example-story.json")
        self.package = valid_package()

    def test_accepts_valid_package(self):
        self.assertEqual(validate_package(self.path, self.package), [])

    def test_accepts_named_source_without_public_url(self):
        self.package["sources"] = [{"role": "primary", "name": "Official publisher — announcement title"}]
        self.assertEqual(validate_package(self.path, self.package), [])

    def test_rejects_source_without_name(self):
        self.package["sources"] = [{"url": "https://example.com/source"}]
        errors = validate_package(self.path, self.package)
        self.assertTrue(any("source 1 needs a non-empty name" == error for error in errors))

    def test_rejects_short_narration(self):
        self.package["narration"] = "Too few words."
        errors = validate_package(self.path, self.package)
        self.assertTrue(any("minimum is 140" in error for error in errors))

    def test_rejects_missing_scene_title(self):
        self.package["scenes"][2]["title"] = ""
        errors = validate_package(self.path, self.package)
        self.assertTrue(any("scene 3 needs a non-empty title" == error for error in errors))

    def test_rejects_mismatched_scene_narration(self):
        self.package["scenes"][0]["narration"] = "A different scene script."
        errors = validate_package(self.path, self.package)
        self.assertTrue(any("must equal scene narration" in error for error in errors))

    def test_rejects_non_https_source(self):
        self.package["sources"][0]["url"] = "http://example.com/source"
        errors = validate_package(self.path, self.package)
        self.assertTrue(any("URL must be a valid HTTPS URL" in error for error in errors))

    def test_rejects_invalid_date_in_filename(self):
        errors = validate_package(Path("2026-02-30-example.json"), self.package)
        self.assertTrue(any("invalid calendar date" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
