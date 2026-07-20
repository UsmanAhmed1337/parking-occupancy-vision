# parking-occupancy-vision

Tracks how long each vehicle occupies a parking booth, and counts arrivals across a
entry line. Detection and tracking run on YOLO; results are exported to CSV and
rendered in a small static dashboard.

## What it does

Each frame, every detected vehicle's box center is mapped to a booth region. A
vehicle's first appearance in a booth opens a duration record; subsequent frames
extend it. Separately, an Ultralytics `ObjectCounter` counts cars crossing a line
across the entrance.

```bash
pip install -r requirements.txt
python main.py        # expects data/car_park_video.mp4
```

Press `q` to stop. Opens an OpenCV window, so it needs a display.

Outputs land in `data/`:

| File | Contents |
| --- | --- |
| `car_durations.csv` | Per (vehicle, booth): start, end, duration in seconds |
| `booth_occupancy.csv` | Total occupied seconds per booth |
| `cars_in_log.csv` | Cumulative arrival count, sampled every 10 seconds |

`analytics/` is a static HTML/JS dashboard over those CSVs. They are not committed,
so run `main.py` first — on a fresh clone the dashboard renders empty.

## Booth regions must be redrawn per camera

`BOOTHS` at the top of `main.py` holds four rectangles in **image coordinates**,
hard-coded for one specific camera:

```python
BOOTHS = [
    {"id": 1, "coords": (200, 150, 300, 250)},
    ...
]
```

They are not derived from the scene, so they are wrong for any other feed — and
worth verifying even on the intended one. On the footage this was developed
against (848×384), roughly **three quarters of vehicle detections fall outside
every booth**: the median detection center sits at y≈87 while the booth bands span
y=150–250. Booths 2 and 3 register nothing at all.

So the numbers this produces are only as good as those rectangles. Before trusting
any output, draw the booths over a still from your own camera and confirm vehicles
actually land inside them. Deriving the regions from the scene — or marking them
through a UI instead of a literal — is the obvious next thing to build.

## Tracking runs on the full frame

An earlier version cropped to a single booth's region before tracking. That has two
consequences worth naming, because both fail quietly:

1. Every other booth is drawn on screen but never measured, so the output looks
   complete while covering one region.
2. Tracker IDs reset each time a vehicle crosses the crop boundary, which splits one
   vehicle's stay into several short records and undercounts every duration.

Duration records are keyed by `(vehicle_id, booth)`, so a vehicle returning to the
same booth continues its record, while moving to a different booth opens a new one.

## Footage

Not included — the source video is recorded at a real site and shows identifiable
vehicles and plates. Supply your own as `data/car_park_video.mp4`.

Model weights are excluded too. `main.py` uses stock COCO weights (`yolo11m` for
tracking, `yolo11n` for the line counter), which Ultralytics downloads on first run.
Vehicle classes are COCO 2/5/7 — car, bus, truck.
