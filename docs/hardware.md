# Hardware

The Pi does not drive motors or ultrasonics. It sends JSON over USB to an ESP32. Pin numbers below are ESP32 GPIO. The same map is in `src/langrover/hardware/pins.py` and `firmware/esp32/esp32_firmware.ino`. Protocol fields are in [specs/system/esp32-protocol.md](../specs/system/esp32-protocol.md).

## Parts

- Raspberry Pi 5
- ESP32 development board
- USB cable that carries data
- 2× TB6612FNG dual motor drivers
- 4× DC motors, 6–12 V
- 4× HC-SR04 ultrasonic sensors
- Separate motor supply, 6–12 V. Do not power motors from the Pi 5 V pin.
- Common ground between the motor supply, the ESP32, and the driver logic supply

Pi Camera 3 is optional. See [vision.md](vision.md).

## ESP32 pins

Ultrasonic (TRIG, ECHO). ECHO pins are input-only:

- Front: 23, 34
- Left: 18, 35
- Right: 17, 36
- Rear: 16, 39

TB6612FNG driver 1, front motors. STBY is GPIO 21 and must be high for the driver to run.

- Front left: IN1 25, IN2 26, PWM 27
- Front right: IN1 14, IN2 12, PWM 13

TB6612FNG driver 2, rear motors. STBY is GPIO 22.

- Rear left: IN1 33, IN2 32, PWM 15
- Rear right: IN1 5, IN2 4, PWM 2

The sketch pulses TRIG and reads ECHO directly. It does not level-shift. A 30 ms echo timeout, or a sample that has not happened yet, is distance `-1.0`. Wire echo so that signal is safe for the ESP32 pin you are using.

Motor VM on each TB6612FNG is the motor supply. Keep that supply off the Pi 5 V pin. VCC is the driver logic supply. GND is shared with the ESP32. The sketch drives both STBY pins high during `setup`.

## Run against hardware

Put the robot on blocks before the first motor test.

```bash
export USE_GPIO_ACTIONS=true
export USE_REAL_SENSORS=true
python -m langrover
```

`ESP32_SERIAL_PORT` is stored on `Config` and is not read by the motor or sensor classes. They open `/dev/ttyACM0` at 115200. A move longer than 0.5 s is acked by the ESP32 only after it finishes, and the Python client stops waiting at 0.5 s. See [specs/system/known-gaps.md](../specs/system/known-gaps.md) and [specs/system/esp32-protocol.md](../specs/system/esp32-protocol.md).

`python -m langrover.hardware.pins` prints the pin table. `python -m langrover.hardware.motors` and `python -m langrover.hardware.sensors` are manual hardware tests and will try to open the serial port.
