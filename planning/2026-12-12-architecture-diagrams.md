# Architecture diagrams

- Date: 2026-12-12
- Status: snapshot, pre-build
- Refresh: tasks/010-architecture-diagrams/ after tasks `002` through `009` are implemented. That task writes `docs/architecture.md` from the code. This file stays as the record of the pictures drawn during planning.

This is not a part-by-part circuit. The buck module and the capacitor values are not in the repo.

## Rover, high level

The Pi decides. The ESP32 moves motors and reads ultrasonics. The battery feeds the motor drivers directly. A buck feeds only the Pi.

```mermaid
flowchart TD
  battery[Two cell battery]
  buck[Buck at 5.1 V]
  pi[Raspberry Pi 5]
  esp[ESP32]
  drivers[Two TB6612 drivers]
  motors[Four DC motors today]
  sensors[Four HC-SR04]
  cam[Camera on the Pi optional]

  battery --> buck
  battery --> drivers
  buck --> pi
  cam --> pi
  pi -->|USB JSON| esp
  esp --> drivers
  esp --> sensors
  drivers --> motors
```

A decided mode, not built: `diff2` uses the left and right motors only, plus a free ball near the center. `skid4` is the four-motor mix above. The Pi still sends move, turn, and stop.

## What a cycle does today

```mermaid
flowchart TD
  sense[Read front left and right plus the camera]
  world[WorldState]
  model[One tool calling model call]
  tools[Run every tool call or the text fallback]
  act[Print the move or send JSON]
  sense --> world --> model --> tools --> act
```

The model may call `move_forward`, `turn_left`, `turn_right`, `stop`, `greet_person`, `greet_cat`, or `greet_dog`. The prompt asks for one call. The code runs every call it gets. If the text has no tool call, the first matching word wins, and if none match the rover moves forward 30 cm. Distance limits are sentences in the prompt.

## Decided cycle, not built

```mermaid
flowchart TD
  sense[Read distances and camera]
  greet[Greet if the winner is new: cat then dog then person]
  memory[Update the room sketch]
  model[One model call when this cycle did not greet]
  check[Refuse a move into a close side]
  act[Print or send JSON]
  ack[ESP32 answers then runs the wheels]
  sense --> greet
  greet -->|no greet this cycle| memory
  greet -->|greeted| act
  memory --> model --> check --> act --> ack
```

The sketch is written only when real sensors are on. A laptop run does not save it. Wrong ultrasonic samples stay as they are: `0` or missing becomes 200 cm.

## Power and signals

```mermaid
flowchart LR
  pack[Battery about 7.4 V]
  vm[Motor VM on both drivers]
  buck[Buck current knob is a ceiling]
  gpio[Pi GPIO 5 V pins 2 and 4]
  usb[Pi USB serial]
  esp[ESP32]
  pack --> vm
  pack --> buck --> gpio
  gpio --> usb --> esp
```

Common ground ties the battery, the buck, the Pi, the ESP32, and the drivers. The wall USB-C supply is not connected while the buck feeds the GPIO pins. Motor VM is not the Pi's 5 V pin.

ESP32 GPIO, same numbers in the sketch and in `hardware/pins.py`:

```mermaid
flowchart TD
  esp[ESP32]
  esp --> fl[Front left IN 25 26 PWM 27]
  esp --> fr[Front right IN 14 12 PWM 13]
  esp --> rl[Rear left IN 33 32 PWM 15]
  esp --> rr[Rear right IN 5 4 PWM 2]
  esp --> stby[STBY 21 and 22 held high]
  esp --> uf[Front ultrasonic TRIG 23 ECHO 34]
  esp --> ul[Left ultrasonic TRIG 18 ECHO 35]
  esp --> ur[Right ultrasonic TRIG 17 ECHO 36]
  esp --> ub[Rear ultrasonic TRIG 16 ECHO 39]
```

Rear is read by the ESP32 and dropped by `WorldState` today. Keeping it is task `002`, still draft.

## Agent

```mermaid
flowchart TD
  snap[World snapshot in the human message]
  bind[bind_tools then one invoke]
  calls{Tool calls?}
  run[Run each call in order]
  text[Match move_forward turn_right turn_left or stop]
  defaultMove[Otherwise move forward 30 cm]
  snap --> bind --> calls
  calls -->|yes| run
  calls -->|no| text
  text -->|no word matched| defaultMove
```

Providers that exist are Ollama and OpenAI. `hailo` is rejected. Simulation prints the action. GPIO sends the JSON.
