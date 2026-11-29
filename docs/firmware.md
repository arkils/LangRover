# ESP32 firmware

Sketch: [firmware/esp32/esp32_firmware.ino](../firmware/esp32/esp32_firmware.ino). Protocol: [specs/system/esp32-protocol.md](../specs/system/esp32-protocol.md).

The sketch uses ArduinoJson and USB serial at 115200. Core 0 reads commands and drives motors. Core 1 samples the four HC-SR04 sensors about every 100 ms and prints a `sensor_state` line about every 500 ms. A sensor command returns the cached sample. An echo timeout is `-1.0`. The command list is [specs/system/esp32-protocol.md](../specs/system/esp32-protocol.md).

## PlatformIO

Open `firmware/esp32` as a PlatformIO project. `platformio.ini` targets `esp32dev`, depends on ArduinoJson 7, and uploads at 921600.

```bash
cd firmware/esp32
pio run -t upload
pio device monitor
```

## Arduino IDE

1. Install Arduino IDE 2.
2. Add `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json` under Additional Board Manager URLs.
3. Install the ESP32 boards and the ArduinoJson library.
4. Open `firmware/esp32/esp32_firmware.ino`, select the ESP32 Dev Module, and upload.

## OTA

USB upload works with no Wi-Fi. For OTA, copy `secrets.h.example` to `secrets.h` in the same folder and set `WIFI_SSID`, `WIFI_PASSWORD`, and `OTA_PASSWORD`. `secrets.h` is gitignored. A missing file or an empty SSID compiles with OTA disabled. The hostname is `langrover-esp32`. The PlatformIO env `esp32dev_ota` uploads with `pio run -e esp32dev_ota -t upload` after the board is already on the network.
