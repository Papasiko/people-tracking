import tempfile
import unittest
from pathlib import Path

from input_validation import validate_input_files


class TestValidateInputFiles(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)
        self.video = self.root / "sample.mp4"
        self.model = self.root / "model.pt"
        self.video.write_bytes(b"video placeholder")
        self.model.write_bytes(b"model placeholder")

    def test_returns_path_objects_for_existing_files(self):
        video_path, model_path = validate_input_files(self.video, self.model)

        self.assertEqual(video_path, self.video)
        self.assertEqual(model_path, self.model)

    def test_reports_missing_video_file(self):
        with self.assertRaisesRegex(FileNotFoundError, "video file"):
            validate_input_files(self.root / "missing.mp4", self.model)

    def test_reports_missing_model_file(self):
        with self.assertRaisesRegex(FileNotFoundError, "model file"):
            validate_input_files(self.video, self.root / "missing.pt")

    def test_reports_both_missing_files(self):
        with self.assertRaisesRegex(FileNotFoundError, "video file.*model file"):
            validate_input_files(
                self.root / "missing.mp4",
                self.root / "missing.pt",
            )


if __name__ == "__main__":
    unittest.main()
