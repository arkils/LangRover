# Architecture

Pictures of the rover as the code and the hardware notes describe it after tasks `002` through `009`. Pin numbers are the ones in `src/langrover/hardware/pins.py` and `firmware/esp32/esp32_firmware.ino`. Those two files agree.

[planning/2026-12-12-architecture-diagrams.md](../planning/2026-12-12-architecture-diagrams.md) is the pre-build snapshot. It stays as the record of the pictures drawn before those tasks. This page is the one that matches the code.

The buck part number and the capacitor values are not in the repo. This is not a part-by-part circuit.

## Rover

The Pi decides. The ESP32 moves the motors and reads the ultrasonics. The battery feeds the motor drivers. A buck feeds only the Pi. The camera is optional. Laptop simulation runs the same decision cycle and prints the action instead of sending USB JSON.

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

## Decision cycle

`python -m langrover` reads the world, updates the room sketch, then either greets or asks the model once. The distance check runs when a motion is about to execute. The trace is written after that motion. `data/room.json` is written only when real sensors are on.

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

A greet winner is the first kind present: cat, then dog, then person. `people_count > 0` counts as a person only when no cat and no dog are present. The same winner on a later cycle does not greet again. One cycle with no winner clears the latch.

The sketch starts at place 0. Sensing again without a move updates that place. After a successful `move_forward`, `turn_left`, or `turn_right`, the next sense opens a new place. `stop` and a greeting do not. Heading and position are guesses from the commands. A stored `0` or a missing distance becomes 200 cm before `WorldState` is built. A firmware timeout of `-1.0` still fails that model.

The Pi listens 0.5 s for the motor ack. On the GPIO path it still sleeps the guessed duration after that ack. Simulation only prints `[ACTION]` lines.

Behavior detail: [specs/system/decision-cycle.md](../specs/system/decision-cycle.md) and [specs/system/room-sketch.md](../specs/system/room-sketch.md).

## Power and signals

Common ground ties the battery, the buck, the Pi, the ESP32, and the drivers. Motor VM on both drivers is the battery. The buck feeds only the Pi, on the 5 V GPIO pins 2 and 4. The wall USB-C supply stays disconnected while the buck feeds those pins. Motor VM is not the Pi 5 V pin. The buck's current knob is a ceiling, not a measured setpoint.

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

Driver VCC is the logic supply. GND is shared with the ESP32. Both STBY pins are driven high in `setup`. The Python client opens `/dev/ttyACM0` at 115200. `ESP32_SERIAL_PORT` is stored on `Config` and is not read by that client.

## ESP32 pins

Same numbers in `src/langrover/hardware/pins.py` and `firmware/esp32/esp32_firmware.ino`. Echo pins are the input-only GPIOs.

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

The rear reading is stored on `WorldState`. Wiring notes: [hardware.md](hardware.md).

## Agent

A cycle that greets does not reach this flow. A cycle that does not greet does it once. It is not a ReAct loop. Nothing sets `max_iterations`.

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

The prompt asks for one tool. The code runs every tool call in the response. `turn_right` is tested before `turn_left`. Tool amounts clamp to 10–100 cm and 15–90 degrees. The memory summary carries the place, the guessed heading, all four distances, sightings as kind and place, and the last five commands. The sensor lines in that message list front, left, and right. Rear is in the summary.

Providers that exist are OpenAI and Ollama. `get_llm` rejects `hailo`.
