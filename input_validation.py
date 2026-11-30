"""Small, dependency-free validation helpers for the video demo."""

from pathlib import Path
from typing import Union


PathValue = Union[str, Path]


def validate_input_files(video_path: PathValue, model_path: PathValue):
    """Return input paths as Path objects or raise a clear error for missing files."""
    video_file = Path(video_path).expanduser()
    model_file = Path(model_path).expanduser()

    missing = []
    if not video_file.is_file():
        missing.append(f"video file '{video_file}'")
    if not model_file.is_file():
        missing.append(f"model file '{model_file}'")

    if missing:
        raise FileNotFoundError("Required input not found: " + "; ".join(missing))

    return video_file, model_file
