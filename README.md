# People Tracking & Counting

A real-time video analytics experiment that detects and tracks people with **Ultralytics YOLO** and **OpenCV**, then counts unique tracked people crossing a configured horizontal line.

The application reads a video file, detects the person class, and uses the bottom-center point of each bounding box as the crossing reference. A person is counted only when the interpolated crossing point falls within the visible line segment.

## Features

- Person detection with the local `yolo11n.pt` model
- Persistent object tracking between video frames
- Per-track ID handling
- One-direction line-crossing count (top to bottom)
- Crossing validation against the visible line segment
- Duplicate count prevention for IDs already counted
- Bounding-box and foot-point visualization
- Live count and counting-line overlay
- Clear validation errors for missing video or model files
- Configurable video and model paths through command-line arguments
- Unit tests for line-crossing and input-validation edge cases
- GitHub Actions workflow that runs unit tests on pushes and pull requests
- Custom BoT-SORT configuration file included for future tracker tuning

## Project structure

```text
people-tracking/
├── .github/
│   └── workflows/
│       └── tests.yml           # Automated unit tests
├── counting_line.py            # Isolated line-crossing logic
├── input_validation.py         # Input file validation helpers
├── main.py                     # Video processing, tracking, and CLI
├── tests/
│   ├── test_counting_line.py
│   └── test_input_validation.py
├── yolo11n.pt                  # YOLO11 nano model weights
├── botsort_custom.yaml         # Custom BoT-SORT settings (not currently passed by main.py)
├── requirements.txt            # Python dependencies
└── videos/
    └── input.mp4               # Default input video
```

## Requirements

- Python 3.10 or newer
- A working desktop environment for the OpenCV preview window

Install dependencies from the repository root:

```bash
python -m pip install -r requirements.txt
```

## Run

From the repository root:

```bash
python main.py
```

By default, the script opens `videos/input.mp4`, loads `yolo11n.pt`, and displays a window named **Video**. Press **Q** while the preview window is focused to stop processing.

You can provide a different video or model path:

```bash
python main.py --video path/to/video.mp4 --model path/to/model.pt
```

The program validates both paths before starting and reports which required input is missing.

## Automated tests

The line-crossing and input-validation helpers are kept independent of YOLO and OpenCV, so the unit tests can run without downloading model weights or opening a camera.

Run all tests with Python's built-in `unittest` runner:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs this command automatically on pushes and pull requests targeting `main`.

## Counting logic

1. YOLO runs tracking on each frame with persistent track IDs.
2. Detections whose class ID is not `0` are ignored (class `0` is the person class in the included YOLO model).
3. The bottom-center point of each person's bounding box is used as the reference point.
4. When a tracked point moves from above the line to the line or below it, the code interpolates its X coordinate at the crossing moment.
5. The crossing is counted only when that interpolated X coordinate falls between the line endpoints, currently `600` and `1000`.
6. Each track ID is counted at most once during a run.

The counting line is drawn from `(600, 500)` to `(1000, 500)`. The current implementation counts top-to-bottom crossings only.

## Configuration and limitations

- The default video path, model path, and counting-line coordinates are configurable in code or through the command line for the input files.
- The included `botsort_custom.yaml` is not currently supplied to `model.track()`; the script therefore uses the tracker default selected by the installed Ultralytics version.
- Counts depend on stable tracking IDs. Occlusion, crowded scenes, fast movement, or tracker ID switches can affect results.
- The current logic does not count people moving in the opposite direction.
- The script keeps counted IDs in memory and resets the count each time it is started.
- The project is an experimental video analytics demo, not a validated people-counting system.

## Next improvements

- Make the counting-line coordinates configurable
- Support both entry and exit directions
- Export timestamped counting events to CSV
- Add end-to-end tests using short sample videos
