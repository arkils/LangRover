# LangRover

LangRover is a Python robot loop. Each cycle reads distances and a camera snapshot, updates a room sketch, then greets a newly seen cat, dog, or person or asks a chat model for one tool call. Motion is printed in simulation, or sent to an ESP32 when GPIO actions are on.

Laptop simulation is the default. A Raspberry Pi 5 plus an ESP32, two TB6612FNG drivers, four DC motors, and four HC-SR04 sensors is the hardware path. The decision code is the same either way.

`specs/system/` is the behavior source of truth. This page is the guide that GitHub shows on the repository home.

## Contents

- [How a cycle works](#how-a-cycle-works)
- [Architecture](#architecture)
- [Run on a laptop](#run-on-a-laptop)
- [Configuration](#configuration)
- [Project layout](#project-layout)
- [Skills](#skills)
- [Vision](#vision)
- [Hardware](#hardware)
- [ESP32 firmware](#esp32-firmware)
- [Raspberry Pi 5](#raspberry-pi-5)
- [Development process](#development-process)
- [Known gaps](#known-gaps)

## How a cycle works

```mermaid
flowchart TD
  sense["read_world_state: front, left, right, rear, and the camera"]
  world[WorldState]
  memory["Update the current place or open one for a pending move. Refresh sightings"]
  greet{"New greet winner?"}
  skill["Run that skill. No model call"]
  greetCheck["Each greeting step: run it if clear. The first blocked step stops and skips the rest"]
  model["One bind_tools and one invoke. The human message includes the sketch summary"]
  navCheck["Each navigation or fallback move: run it if clear. A forbidden move turns 45 degrees toward the open side, or stops"]
  acted["CLI prints the action, or GPIO sends JSON"]
  ack["ESP32 acks when it accepts the move, then changes the wheels"]
  record["Record what ran. Save the room file only when real sensors are on"]

  sense --> world --> memory --> greet
  greet -->|cat, then dog, then person| skill --> greetCheck --> acted
  greet -->|same winner, or none| model --> navCheck --> acted
  acted -->|GPIO motor command| ack
  acted --> record
```

A cycle that greets makes no model call. A cycle that does not greet makes one model call. It is not a ReAct `AgentExecutor`. The prompt asks for exactly one tool. The code runs every tool call in the response. If the model returns plain text, the first matching word wins, in this order: `move_forward`, `turn_right`, `turn_left`, `stop`. If none of those words appear and the front is clear, the fallback moves forward 30 cm. If the front is blocked, that unparsed text turns 45 degrees toward the more open allowed side, or stops.

The room sketch is updated on both kinds of cycle. `data/room.json` is read and written only when real sensors are on. Simulation keeps the sketch in memory and does not touch that file.

The sketch is a chain of places. The rover starts at place 0. Sensing again without a move updates that place. After `move_forward`, `turn_left`, or `turn_right`, the next sense opens a new place and a link labeled `commanded`. `stop` and a greeting do not open a place. Two places stay separate even when the guessed positions are close. Heading and position are guesses from the commands: heading 0 faces +x, a left turn adds degrees, and a forward move steps along that heading. The summary says they are guesses and asks the model not to write coordinates.

A sighting is a kind and a place, such as "a dog at place 4". The same kind at the same place updates confidence and `last_seen`. There is no name and no identity across time. `people_count` by itself does not add a person row.

The trace keeps the last five commands, each with its arguments and whether the call returned. A greeting is one entry. Its turns are not separate places. A failed move is kept on the trace and does not open a place. The next cycle's summary includes that trace. Sketch detail: [specs/system/room-sketch.md](specs/system/room-sketch.md).

The prompt states the same limits the check enforces: no forward under 30 cm, and no turn toward a side under 25 cm. Those numbers are `MIN_SAFE_DISTANCE_CM` and `CRITICAL_DISTANCE_CM`. A forbidden navigation move uses that turn-or-stop. A greeting prints its hello, runs each clear step, and stops at the first blocked step.

A new cat, dog, or person in view is greeted before the model is asked. Order is cat, then dog, then person. The same kind staying in view does not greet again, and that cycle asks the model. One cycle without that kind clears the latch.

Full write-up: [specs/system/decision-cycle.md](specs/system/decision-cycle.md).

## Architecture

The same pictures are written up in [docs/architecture.md](docs/architecture.md). Pin numbers match `src/langrover/hardware/pins.py` and `firmware/esp32/esp32_firmware.ino`.

### Rover

The Pi decides. The ESP32 moves the motors and reads the ultrasonics. The battery feeds the drivers. A buck feeds only the Pi.

```mermaid
flowchart TD
  battery[Two cell battery]
  buck[Buck to the Pi only]
  pi[Raspberry Pi 5]
  esp[ESP32]
  drivers[Two TB6612FNG drivers]
  motors[Four DC motors]
  sensors[Four HC-SR04]
  cam[Pi Camera 3 optional]

  battery --> buck
  battery --> drivers
  buck --> pi
  cam --> pi
  pi -->|USB JSON| esp
  esp --> drivers
  esp --> sensors
  drivers --> motors
```

### Power and signals

Common ground ties the battery, the buck, the Pi, the ESP32, and the drivers. Motor VM is the battery. The buck feeds only the Pi.

```mermaid
flowchart LR
  pack["Battery about 7.4 V"]
  vm["Motor VM on both drivers"]
  buck["Buck toward 5.1 V"]
  gpio["Pi 5 V pins 2 and 4"]
  usb["Pi USB serial"]
  esp[ESP32]
  pack --> vm
  pack --> buck --> gpio
  gpio --> usb --> esp
```

### ESP32 pins

```mermaid
flowchart TD
  esp[ESP32]
  esp --> fl["Front left IN 25 26 PWM 27"]
  esp --> fr["Front right IN 14 12 PWM 13"]
  esp --> rl["Rear left IN 33 32 PWM 15"]
  esp --> rr["Rear right IN 5 4 PWM 2"]
  esp --> stby["STBY 21 front and 22 rear, held high"]
  esp --> uf["Front ultrasonic TRIG 23 ECHO 34"]
  esp --> ul["Left ultrasonic TRIG 18 ECHO 35"]
  esp --> ur["Right ultrasonic TRIG 17 ECHO 36"]
  esp --> ub["Rear ultrasonic TRIG 16 ECHO 39"]
```

### Agent

A greet cycle does not reach this flow. Any other cycle does it once.

```mermaid
flowchart TD
  snap["Human message: front, left, right, vision, and the memory summary"]
  bind["bind_tools then one invoke"]
  calls{"Tool calls?"}
  run["Run each call in order"]
  text["First matching word: move_forward, turn_right, turn_left, stop"]
  defaultMove["No word: ask for move_forward 30 cm"]
  check["Distance check, then the motion that is allowed"]

  snap --> bind --> calls
  calls -->|yes| run --> check
  calls -->|no| text
  text -->|a word matched| check
  text -->|none matched| defaultMove --> check
```

## Run on a laptop

Python 3.10 or newer.

```bash
./scripts/setup.sh
cp .env.example .env
./scripts/run.sh
```

Windows: `.\scripts\setup.ps1` then `.\scripts\run.ps1`.

`setup.sh` creates `./venv` and installs the package with dev extras (`pip install -e ".[dev]"`). That extra is pytest, black, and ruff. YOLO is a separate extra.

`./scripts/run.sh` checks Ollama at `http://localhost:11434` and pulls `qwen2.5:0.5b` when the provider is `ollama`.

```bash
./scripts/run.sh --no-ollama
./scripts/run.sh --model mistral
./scripts/run.sh --vision          # installs ultralytics and opencv, enables YOLO for that process
```

Windows flags are `-NoOllama`, `-Model`, and `-Vision`.

After setup, from the repository root with the virtualenv active:

```bash
python -m langrover
./scripts/test.sh                  # pytest; no live model, camera, or serial port
```

`test.sh` expects the `./venv` directory from `setup.sh`.

## Configuration

Copy [.env.example](.env.example) to `.env` and run from the repository root. `app.py` loads that file before `Config` is imported.

| Variable | Default | Effect |
|----------|---------|--------|
| `LLM_PROVIDER` | `ollama` | `ollama` or `openai`. `hailo` is stored and then rejected. |
| `OLLAMA_MODEL` | `qwen2.5:0.5b` | Local model name. |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server. |
| `OPENAI_API_KEY` | empty | Required only for `openai`. The model is `gpt-4o-mini`. |
| `USE_GPIO_ACTIONS` | `false` | CLI print, or motors via the ESP32. |
| `USE_REAL_SENSORS` | `false` | Random distances, or ESP32 ultrasonics. |
| `USE_REAL_CAMERA` | `false` | Mock camera, or Pi Camera 3. |
| `USE_REAL_VISION` | `false` | Mock detector, or YOLOv8. |
| `YOLO_MODEL` | `nano` | `nano`, `small`, `medium`, `large`, `xlarge`. |
| `DEFAULT_MOTOR_SPEED` | `70` | Speed percent passed to GPIO actions. |
| `SIMULATION_STEPS` | `10` | Number of cycles. |
| `DECISION_CYCLE_DELAY` | `1` | Seconds between cycles. |

`ESP32_SERIAL_PORT` defaults to `/dev/ttyACM0` on `Config` and is not read by the motor or sensor classes. They open `/dev/ttyACM0` at 115200 themselves.

OpenAI:

```bash
export LLM_PROVIDER=openai
export OPENAI_API_KEY=sk-...
python -m langrover
```

Every key is listed in [specs/system/config.md](specs/system/config.md).

## Project layout

| Path | What it is |
|------|------------|
| [specs/system/](specs/system/) | Current behavior, including known gaps |
| [specs/features/](specs/features/) | A spec for each change |
| [tasks/](tasks/) | Plan and test record for each change |
| [docs/](docs/) | The same procedures as the sections below |
| `src/langrover/` | The package. Entry point: `python -m langrover` |
| `firmware/esp32/` | Arduino sketch and PlatformIO project |
| `scripts/` | setup, run, test, cleanup |
| `tests/` | Pytest, simulation only |

Packages inside `src/langrover/`:

| Package | Role |
|---------|------|
| `brain` | One `bind_tools` plus `invoke` per cycle, and the system prompt. A greet cycle makes no call. |
| `skills` | `greet_person`, `greet_cat`, `greet_dog` |
| `world` | `WorldState` and `read_world_state` |
| `memory` | Room sketch: places, links, sightings, and the last five commands. |
| `actions` | `RobotActions`, CLI print, GPIO via the ESP32 |
| `hardware` | Serial, motors, sensors, ESP32 pin map |
| `vision` | Mock or Pi camera, mock or YOLO |
| `models` | `openai` and `ollama` |

## Skills

A skill is a named behavior the model can call. Subclass `Skill`, implement `name`, `description`, `trigger_objects`, and `execute`, then register an instance. The agent does not need a new branch for each skill.

Built-ins, registered at startup:

| Skill | Trigger | Motion |
|-------|---------|--------|
| `greet_person` | `person` | Stop, turn left 20°, right 40°, left 20° |
| `greet_cat` | `cat` | Turn left 20°, right 40°, left 20° |
| `greet_dog` | `dog` | Forward 10 cm, then stop |

Trigger names are a hint in the prompt. The model can still call any registered skill. A newly seen cat, dog, or person is also greeted by the cycle itself, before the model is asked.

Contract and examples: [specs/system/skills.md](specs/system/skills.md).

## Vision

The default is a mock camera and a mock detector. No extra packages.

On a Raspberry Pi, `picamera2` comes from apt because it links against system libcamera:

```bash
sudo apt install -y python3-libcamera python3-picamera2 python3-kms++
```

`./scripts/setup.sh` does that apt step, and creates the venv with `--system-site-packages`, when the machine is a Pi. It does not install YOLO. The Pi-only import of `ultralytics` fails and the script continues.

```bash
source venv/bin/activate
pip install -e ".[vision]"
```

Enable the camera in `raspi-config`, then `libcamera-hello --list-cameras`. Camera Module 3 reports `imx708`.

In `.env`:

```env
USE_REAL_CAMERA=true
USE_REAL_VISION=true
YOLO_MODEL=nano
```

`nano` loads `yolov8n.pt` on first use. If the import or the weight load fails, the cycle falls back to the mock detector.

The loop calls `world.simulator.get_camera`, which honors `USE_REAL_CAMERA`. `PiCamera3` prints `pip install picamera2` when the import fails. Use the apt packages above.

On the YOLO path, `has_faces` means a `person` box was counted. There is no separate face model. Motion on that path is a brightness threshold.

Detail: [docs/vision.md](docs/vision.md) and [specs/system/world-state.md](specs/system/world-state.md).

## Hardware

The Pi does not drive motors or ultrasonics. It sends JSON over USB to an ESP32. Pin numbers below are ESP32 GPIO. The same map is in `src/langrover/hardware/pins.py` and `firmware/esp32/esp32_firmware.ino`. The drawn form is in [docs/architecture.md](docs/architecture.md).

```
Raspberry Pi 5  --USB serial JSON-->  ESP32  --GPIO-->  motors and sensors
  LLM, camera, this package           Core 0: commands
                                      Core 1: ultrasonics
```

Parts:

- Raspberry Pi 5
- ESP32 development board and a USB cable that carries data
- 2× TB6612FNG dual motor drivers
- 4× DC motors, on their own 6–12 V supply. Do not power motors from the Pi 5 V pin
- 4× HC-SR04 ultrasonic sensors
- Common ground between the motor supply, the ESP32, and the driver logic supply

Pi Camera 3 is optional.

Ultrasonic TRIG, ECHO. ECHO pins are input-only:

| Sensor | TRIG | ECHO |
|--------|------|------|
| Front | 23 | 34 |
| Left | 18 | 35 |
| Right | 17 | 36 |
| Rear | 16 | 39 |

TB6612FNG driver 1, front motors. STBY is GPIO 21. The sketch drives it high in `setup`.

| Motor | IN1 | IN2 | PWM |
|-------|-----|-----|-----|
| Front left | 25 | 26 | 27 |
| Front right | 14 | 12 | 13 |

TB6612FNG driver 2, rear motors. STBY is GPIO 22.

| Motor | IN1 | IN2 | PWM |
|-------|-----|-----|-----|
| Rear left | 33 | 32 | 15 |
| Rear right | 5 | 4 | 2 |

The sketch pulses TRIG and reads ECHO directly. It does not level-shift. A 30 ms echo timeout is distance `-1.0`.

Put the robot on blocks before the first motor test.

```bash
export USE_GPIO_ACTIONS=true
export USE_REAL_SENSORS=true
python -m langrover
```

```bash
python -m langrover.hardware.pins       # print the pin table
python -m langrover.hardware.motors     # moves the wheels; opens the serial port
python -m langrover.hardware.sensors    # prints distances; opens the serial port
```

The ESP32 acks a motor command when it accepts it, then runs the wheels. The Python client listens 0.5 s for that ack and, on the GPIO path, waits once for the move duration. Wiring notes: [docs/hardware.md](docs/hardware.md). Protocol: [specs/system/esp32-protocol.md](specs/system/esp32-protocol.md).

## ESP32 firmware

Sketch: [firmware/esp32/esp32_firmware.ino](firmware/esp32/esp32_firmware.ino).

USB serial at 115200. One JSON object per line. Core 0 reads commands and drives motors. Core 1 samples the four HC-SR04 sensors about every 100 ms and prints a `sensor_state` line about every 500 ms. A sensor command returns the cached sample.

PlatformIO, from `firmware/esp32`:

```bash
pio run -t upload
pio device monitor
```

`platformio.ini` targets `esp32dev`, depends on ArduinoJson 7, and uploads at 921600.

Arduino IDE 2: add `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json` as a board manager URL, install the ESP32 boards and ArduinoJson, open the sketch, and upload to the ESP32 Dev Module.

USB upload works with no Wi-Fi. For OTA, copy `firmware/esp32/secrets.h.example` to `secrets.h` in that folder and set `WIFI_SSID`, `WIFI_PASSWORD`, and `OTA_PASSWORD`. `secrets.h` is gitignored. An empty SSID leaves OTA off. The hostname is `langrover-esp32`.

```bash
pio run -e esp32dev_ota -t upload
```

Commands the Python client sends: `ping`, `motor` (`forward`, `backward`, `turn_left`, `turn_right`, `stop`), and `sensor` with `type` `ultrasonic` and an `id` of `front`, `left`, `right`, or `rear`. The firmware also accepts `id` `all`, a per-motor `debug` command, and `ota_status`. The Python client does not send those.

## Raspberry Pi 5

1. Flash Raspberry Pi OS Lite (64-bit) with Raspberry Pi Imager. Set hostname, user, Wi-Fi, and SSH. Boot and find the address with `hostname -I`.
2. Install packages:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y git python3-pip python3-venv python3-dev build-essential \
    libcap-dev curl
```

3. Clone, then `./scripts/setup.sh` and `cp .env.example .env`.
4. Install Ollama and the default model:

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen2.5:0.5b
```

5. For the camera and YOLO, follow [Vision](#vision). For motors, flash the ESP32, confirm `ls /dev/ttyACM*`, and set `USE_GPIO_ACTIONS` and `USE_REAL_SENSORS` in `.env`. The open port is `/dev/ttyACM0`. Put the chassis on blocks the first time motors are enabled.

```bash
./scripts/run.sh
```

Hailo / AI HAT fields exist on `Config`. `LLM_PROVIDER=hailo` does not run a model.

Longer form: [docs/raspberry-pi.md](docs/raspberry-pi.md).

## Development process

A behavior change starts as a spec and a task. Numbering is shared: feature `003-foo` and task `003-foo` are the same piece of work.

1. Write `specs/features/NNN-slug/spec.md`. Status moves `draft` → `accepted` → `implemented`.
2. Write `tasks/NNN-slug/plan.md` before code. Link the spec. List steps, files, and risks.
3. Update the matching file in `specs/system/` in the same change.
4. Fill `tasks/NNN-slug/test-record.md` with the commands you ran and what you did not run. Then set the spec to `implemented`.

Templates: [specs/README.md](specs/README.md) and [tasks/README.md](tasks/README.md). Cursor rules in `.cursor/rules/` point agents at this sequence.

A new agent session starts at [AGENTS.md](AGENTS.md), then [planning/START.md](planning/START.md).

The working phase is in [docs/phase.md](docs/phase.md). `planning` means discussion and notes in [planning/](planning/) only. Set `phase: development` there when implementation should start.

Agents edit files only. Commit and push stay with you while `agent_git_write` is `false` in [docs/agent-access.md](docs/agent-access.md). Set that flag to `true` if you later want an agent to publish.

System specs:

- [Decision cycle](specs/system/decision-cycle.md)
- [World state](specs/system/world-state.md)
- [Skills](specs/system/skills.md)
- [Actions and hardware](specs/system/actions-and-hardware.md)
- [ESP32 protocol](specs/system/esp32-protocol.md)
- [Configuration](specs/system/config.md)
- [Known gaps](specs/system/known-gaps.md)

## Known gaps

Recorded so the guide matches the code. Closing one of these is a feature spec, not a silent edit.

- `LLM_PROVIDER=hailo` is rejected.
- `target_visible` is random in simulation and always false on real sensors.
- A sensor reading of `0` or `None` becomes 200 cm. A firmware timeout of `-1.0` fails `WorldState` validation.
- `ESP32_SERIAL_PORT` is not applied. The client opens `/dev/ttyACM0`.
- YOLO motion is a brightness threshold. `has_faces` is not a face detector.

The full list is [specs/system/known-gaps.md](specs/system/known-gaps.md).
