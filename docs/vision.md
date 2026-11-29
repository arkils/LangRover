# Vision

What the detectors put into `WorldState` is specified in [specs/system/world-state.md](../specs/system/world-state.md). This page is how to turn the real camera and YOLO on.

Default is a mock camera and a mock detector. No extra packages.

## Raspberry Pi Camera 3

`picamera2` comes from apt, because it links against the system libcamera.

```bash
sudo apt install -y python3-libcamera python3-picamera2 python3-kms++
python3 -m venv venv --system-site-packages
source venv/bin/activate
pip install -e ".[dev,vision]"
```

`./scripts/setup.sh` does the apt step and the `--system-site-packages` venv when `/proc/device-tree/model` or `/etc/rpi-issue` says this is a Pi. It does not install the `vision` extra. The following Pi-only step tries `import ultralytics` and continues when that import fails.

The running loop calls `world.simulator.get_camera`, which honors `USE_REAL_CAMERA`. It does not call `vision.camera.get_camera`. That second function defaults to trying a real camera and looks for `RPi.GPIO`. `PiCamera3` prints `pip install picamera2` when the import fails. Use the apt packages above.

Enable the camera in `raspi-config` if it is not already enabled, then:

```bash
libcamera-hello --list-cameras
```

Camera Module 3 reports `imx708`.

## YOLO

```bash
pip install -e ".[vision]"
```

or `./scripts/run.sh --vision`, which installs `ultralytics` and `opencv-python` and exports `USE_REAL_VISION=true` for that process.

In `.env`:

```env
USE_REAL_CAMERA=true
USE_REAL_VISION=true
YOLO_MODEL=nano
```

`nano` loads `yolov8n.pt` on first use. If the import or the weight load fails, the cycle falls back to `MockVisionDetector`.

On the YOLO path, `has_faces` is true when a `person` box was counted. The mock detector sets `has_faces` from its separate people roll, not from the object list. There is no face model. Motion on the YOLO path is a brightness threshold. See [specs/system/world-state.md](../specs/system/world-state.md) and [specs/system/known-gaps.md](../specs/system/known-gaps.md).
