# Raspberry Pi 5

From a blank card to a simulation loop on the Pi. Wiring is [hardware.md](hardware.md). Camera and YOLO are [vision.md](vision.md). Firmware is [firmware.md](firmware.md).

## Flash

Use Raspberry Pi Imager. Device: Raspberry Pi 5. OS: Raspberry Pi OS Lite (64-bit). In the settings, set hostname, user, Wi-Fi, and SSH. Write the card, boot, and find the address with `hostname -I`.

## Packages

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y git python3-pip python3-venv python3-dev build-essential \
    libcap-dev curl
```

Python must be 3.10 or newer (`python3 --version`).

For the camera, also install `python3-libcamera`, `python3-picamera2`, and `python3-kms++`, and confirm `libcamera-hello --list-cameras` shows the sensor. Details: [vision.md](vision.md).

## This repo

```bash
git clone <your-remote> LangRover
cd LangRover
./scripts/setup.sh
cp .env.example .env
```

On a Pi, `setup.sh` creates the venv with `--system-site-packages` so the apt `picamera2` import works. It does not install YOLO. After setup, install that extra yourself if you want real detection:

```bash
source venv/bin/activate
pip install -e ".[vision]"
```

## Ollama

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen2.5:0.5b
```

`qwen2.5:0.5b` is the default in `.env.example`. A larger model needs a matching `OLLAMA_MODEL` and enough RAM.

## Hardware mode

After the ESP32 is flashed and the USB serial port exists (`ls /dev/ttyACM*`):

```env
USE_GPIO_ACTIONS=true
USE_REAL_SENSORS=true
USE_REAL_CAMERA=true
USE_REAL_VISION=true
```

`ESP32_SERIAL_PORT` in `.env` is not yet applied by the motor code. The open port is `/dev/ttyACM0`. See [specs/system/known-gaps.md](../specs/system/known-gaps.md).

```bash
./scripts/run.sh
```

Put the chassis on blocks the first time motors are enabled.

Hailo / AI HAT settings exist on `Config` and are not a working LLM provider. Do not set `LLM_PROVIDER=hailo`.
