"""Tracks how long each vehicle occupies a parking booth, and counts arrivals.

Booth regions are image coordinates and must be redrawn for a new camera.
See README.
"""

import csv
from collections import defaultdict

import cv2
from ultralytics import YOLO, solutions

# COCO vehicle classes: car, bus, truck.
VEHICLE_CLASSES = [2, 5, 7]

BOOTHS = [
    {"id": 1, "coords": (200, 150, 300, 250)},
    {"id": 2, "coords": (300, 150, 430, 250)},
    {"id": 3, "coords": (430, 150, 580, 250)},
    {"id": 4, "coords": (580, 150, 720, 250)},
]


def load_model(model_path):
    return YOLO(model_path)


def get_booth_for_center(center_x, center_y, booths):
    for booth in booths:
        x1, y1, x2, y2 = booth["coords"]
        if x1 <= center_x <= x2 and y1 <= center_y <= y2:
            return booth["id"]
    return None


def write_to_csv(car_durations, cars_in_log, booth_totals):
    with open("data/car_durations.csv", mode="w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Car ID", "Booth", "Start Time (s)", "End Time (s)", "Duration (s)"])
        for (car_id, booth), times in sorted(car_durations.items()):
            duration = times["end"] - times["start"]
            writer.writerow([car_id, booth, round(times["start"], 2),
                             round(times["end"], 2), round(duration, 2)])

    with open("data/cars_in_log.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Time (seconds)", "Cars IN"])
        writer.writerows(cars_in_log)

    with open("data/booth_occupancy.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Booth", "Occupied Time (s)"])
        for booth in BOOTHS:
            writer.writerow([booth["id"], round(booth_totals[booth["id"]], 2)])


def inference(video_path, model):
    counter = solutions.ObjectCounter(show=False, region=[(200, 200), (720, 200)],
                                      model="models/yolo11n.pt", classes=[2], line_width=1)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"could not open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = 0
    seconds_per_frame = 1 / fps

    cars_in_log = []
    booth_totals = defaultdict(float)
    # Keyed by (car_id, booth): a car that leaves and returns to the same booth
    # continues its existing record, but moving to a different booth opens a
    # new one.
    car_durations = {}

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            frame_count += 1
            current_time = frame_count / fps

            for booth in BOOTHS:
                x1, y1, x2, y2 = booth["coords"]
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            # Tracking runs on the full frame. Cropping to a single booth's
            # region — as an earlier version did — means every other booth is
            # drawn but never measured, and tracker IDs reset each time a car
            # crosses the crop boundary.
            results = model.track(frame, persist=True, classes=VEHICLE_CLASSES,
                                  conf=0.5, verbose=False)
            boxes = results[0].boxes
            if boxes.id is not None:
                for box, car_id in zip(boxes.xyxy, boxes.id):
                    car_id = int(car_id)
                    center_x = (float(box[0]) + float(box[2])) / 2
                    center_y = (float(box[1]) + float(box[3])) / 2

                    booth = get_booth_for_center(center_x, center_y, BOOTHS)
                    if booth is None:
                        continue

                    booth_totals[booth] += seconds_per_frame
                    record = car_durations.get((car_id, booth))
                    if record is None:
                        car_durations[(car_id, booth)] = {"start": current_time,
                                                          "end": current_time}
                    else:
                        record["end"] = current_time

            frame = counter.count(frame)
            cars_in = counter.classwise_counts["car"]["IN"]
            if frame_count % int(fps * 10) == 0:
                cars_in_log.append((round(current_time, 2), cars_in))

            cv2.imshow("Video", frame)
            if cv2.waitKey(25) & 0xFF == ord("q"):
                break
    finally:
        cv2.destroyAllWindows()
        cap.release()

    write_to_csv(car_durations, cars_in_log, booth_totals)


def main():
    model = load_model("models/yolo11m.pt")
    inference("data/car_park_video.mp4", model)


if __name__ == "__main__":
    main()
