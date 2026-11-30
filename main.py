import argparse

import cv2
from ultralytics import YOLO

from counting_line import LINE_START, LINE_END, crosses_counting_line
from input_validation import validate_input_files


def parse_args():
    parser = argparse.ArgumentParser(
        description="Detect, track, and count people crossing a line in a video."
    )
    parser.add_argument(
        "--video",
        default="videos/input.mp4",
        help="Path to the input video (default: videos/input.mp4)",
    )
    parser.add_argument(
        "--model",
        default="yolo11n.pt",
        help="Path to YOLO model weights (default: yolo11n.pt)",
    )
    return parser.parse_args()


def run(video_path, model_path):
    """Run YOLO tracking and count unique top-to-bottom line crossings."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        cap.release()
        raise RuntimeError(f"OpenCV could not open video: {video_path}")

    try:
        model = YOLO(str(model_path))
        count = 0
        counted_ids = set()
        last_positions = {}

        while True:
            success, frame = cap.read()
            if not success:
                break

            results = model.track(frame, persist=True, verbose=False)

            for box in results[0].boxes:
                cls = int(box.cls[0])
                if cls != 0:
                    continue

                if box.id is None:
                    continue

                track_id = int(box.id[0])
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                foot_x = (x1 + x2) // 2
                foot_y = y2
                previous_position = last_positions.get(track_id)

                if (
                    previous_position is not None
                    and track_id not in counted_ids
                    and crosses_counting_line(previous_position, (foot_x, foot_y))
                ):
                    counted_ids.add(track_id)
                    count += 1

                last_positions[track_id] = (foot_x, foot_y)

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.circle(frame, (foot_x, foot_y), 5, (255, 0, 0), -1)

            cv2.putText(
                frame,
                f"Count: {count}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2,
            )
            cv2.line(frame, LINE_START, LINE_END, (0, 0, 255), 3)
            cv2.imshow("Video", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


def main():
    args = parse_args()

    try:
        video_path, model_path = validate_input_files(args.video, args.model)
        run(video_path, model_path)
    except (FileNotFoundError, RuntimeError) as error:
        print(f"Error: {error}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
