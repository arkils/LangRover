# Actions and hardware

`RobotActions` (`src/langrover/actions/base.py`) is the motion interface:

- `move_forward(distance_cm)`
- `turn_left(degrees)`
- `turn_right(degrees)`
- `stop()`

`app.py` uses `GPIORobotActions` when `USE_GPIO_ACTIONS=true` and that import and constructor succeed. Any exception falls back to `CLIRobotActions`. Otherwise it uses `CLIRobotActions` directly.

## CLI

`CLIRobotActions` prints one `[ACTION]` line and does not move hardware.

## GPIO

`GPIORobotActions` holds a `MotorController` and a default speed from `DEFAULT_MOTOR_SPEED` (70).

- Forward duration is `distance_cm / 10` seconds, clamped to 0.1–10. The code assumes about 10 cm/s. It is not calibrated.
- Turn duration is `degrees / 90` seconds, clamped to 0.1–5. The code assumes about 90 degrees/s. It is not calibrated.
- The method sleeps for that duration after sending the command. The firmware also blocks for the same duration before it acks, and the Python client only waits 0.5 s for that ack. See [known gaps](known-gaps.md).
- `stop` sends a motor stop with no duration. `cleanup` stops motors and closes the serial connection.

`MotorController` and `SensorArray` talk to the ESP32 through `get_esp32`. They construct it with their own default port `/dev/ttyACM0` and baud 115200. They do not read `ESP32_SERIAL_PORT` from `Config`. `get_esp32` returns the first instance created in the process and ignores a later port argument.

Commands are no-ops in the sense that the Python methods still return when the serial link is down; `ESP32Serial` prints that it cannot send and returns `False`.

## Pins

Pin numbers in `src/langrover/hardware/pins.py` are ESP32 GPIO, matching `firmware/esp32/esp32_firmware.ino`. They are not Raspberry Pi BCM pins.

Ultrasonic HC-SR04:

- Front: TRIG 23, ECHO 34
- Left: TRIG 18, ECHO 35
- Right: TRIG 17, ECHO 36
- Rear: TRIG 16, ECHO 39

TB6612FNG driver 1 (front): left IN1 25, IN2 26, PWM 27; right IN1 14, IN2 12, PWM 13; STBY 21.

TB6612FNG driver 2 (rear): left IN1 33, IN2 32, PWM 15; right IN1 5, IN2 4, PWM 2; STBY 22.

ECHO pins are input-only GPIOs. STBY must be driven for the drivers to leave standby. PWM in the firmware is 20 kHz, 8-bit.

## Physical stack

Raspberry Pi runs this package, the camera, and the LLM. A USB serial cable carries JSON to the ESP32. The ESP32 drives two TB6612FNG boards (four DC motors) and four HC-SR04 sensors. Motor power is a separate 6–12 V supply from the Pi and ESP32 5 V rails. Common ground is required. The Pi does not bit-bang these GPIO lines.
