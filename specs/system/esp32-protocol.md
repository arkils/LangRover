# ESP32 protocol

USB CDC serial, 115200 baud, one JSON object per line, newline terminated.

Python client: `src/langrover/hardware/esp32_serial.py`. Firmware: `firmware/esp32/esp32_firmware.ino`.

Default port is `/dev/ttyACM0`. Windows examples use `COM3`. The Python client waits about 2 seconds after open, sends `{"cmd":"ping"}`, and treats `{"type":"pong"}` as a live link.

A background thread parses every JSON line onto a queue. A waiter asks for one `type` (`ack` about 0.5 s, `sensor` about 1 s, `pong` about 2 s). A line of another type is put back on the queue.

## Commands the Python client sends

```json
{"cmd": "motor", "action": "forward", "speed": 70, "duration": 1.5}
{"cmd": "motor", "action": "backward", "speed": 70, "duration": 1.5}
{"cmd": "motor", "action": "turn_left", "speed": 70, "duration": 0.5}
{"cmd": "motor", "action": "turn_right", "speed": 70, "duration": 0.5}
{"cmd": "motor", "action": "stop"}
{"cmd": "sensor", "type": "ultrasonic", "id": "front"}
{"cmd": "ping"}
```

`id` is `front`, `left`, `right`, or `rear`. `speed` is a percentage. Omitting `duration` means continuous motion on the Python side. The firmware treats a missing `speed` as 70 and a missing `duration` as 0.

A motor method returns true only when an `ack` arrives with `status` `ok`. A sensor read returns `distance` only when `type` is `sensor` and `id` matches. Other lines are not consumed by these methods.

## Commands the firmware accepts and the Python client does not send

```json
{"cmd": "sensor", "type": "ultrasonic", "id": "all"}
{"cmd": "debug", "subcmd": "motor", "motor": "fl", "direction": "forward", "speed": 70, "duration": 0.5}
{"cmd": "ota_status"}
```

`id` omitted or `"all"` is the same as `"all"`. `motor` is `fl`, `fr`, `rl`, or `rr`. `direction` is `forward`, `backward`, or `stop`.

`ota_status` answers:

```json
{"type": "ota_status", "enabled": false}
```

When OTA is up, the object also has `hostname` and `ip`.

## Responses

Success after a motor or debug-motor command:

```json
{"type": "ack", "status": "ok"}
```

A `forward`, `backward`, `turn_left`, `turn_right`, or `stop` command is acked when it is accepted, before the wheels change. `stop`, and a newer one of those four moves, cancels a running timed move. If `duration` is greater than 0, Core 0 schedules that stop and keeps reading serial. It does not `delay()` for the duration. Duration `0` runs until `stop`. The Python waiter still gives up after 0.5 s. An ack in that window is success, including when the move itself is longer than 0.5 s.

A debug single-motor command is acked after the pins are set, still without waiting out `duration`. That duration stops only the named motor.

Failures use `type` `error`, not an ack:

```json
{"type": "error", "message": "Unknown command"}
```

Messages include `Missing 'cmd' field`, `Missing 'action' field`, `Invalid motor action`, `Invalid sensor id`, `Invalid sensor type`, and `Unknown command`.

One cached distance:

```json
{"type": "sensor", "id": "front", "distance": 45.2}
```

`distance` is the last Core 1 sample, not a new pulse taken for this command. A `pulseIn` timeout (30 ms) or a sample that has not happened yet is `-1.0`. The initial cache is `-1.0` for every sensor.

All four distances, also broadcast by Core 1 about every 500 ms:

```json
{"type": "sensor_state", "front": 45.2, "left": 80.0, "right": 120.0, "rear": 200.0, "timestamp": 12345}
```

The Python sensor method ignores `sensor_state`. `timestamp` is `millis()` on the ESP32.

Ping:

```json
{"type": "pong"}
```

## Firmware runtime

Core 0 reads serial and drives motors. Core 1 samples the four HC-SR04 sensors about every 100 ms, with 10 ms between sensors, and stores the results for later reads. PWM is 20 kHz, 8-bit. Speed 0–100 maps to PWM 0–255. Both STBY pins are driven high at startup.

Wi-Fi OTA is optional. Copy `firmware/esp32/secrets.h.example` to `secrets.h` (gitignored). An empty `WIFI_SSID`, or a missing `secrets.h`, leaves OTA off. USB upload still works. Hostname when OTA is on: `langrover-esp32`.
