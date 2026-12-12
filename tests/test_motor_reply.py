"""Early motor ack and the single GPIO wait. No serial port and no live ESP32."""

import queue
import time

from langrover.actions import gpio_actions
from langrover.hardware.esp32_serial import ESP32Serial


def _disconnected_client() -> ESP32Serial:
    esp = ESP32Serial.__new__(ESP32Serial)
    esp.available = True
    esp.serial_conn = object()
    esp.response_queue = queue.Queue()
    esp.running = False
    return esp


def test_long_move_succeeds_when_ack_is_immediate():
    sent = []
    esp = _disconnected_client()

    def send(command):
        sent.append(command)
        esp.response_queue.put({"type": "ack", "status": "ok"})
        return True

    esp._send_command = send
    started = time.monotonic()
    assert esp.motor_forward(speed=70, duration=3.0) is True
    elapsed = time.monotonic() - started

    assert elapsed < 0.5
    assert sent == [
        {"cmd": "motor", "action": "forward", "speed": 70, "duration": 3.0}
    ]


def test_missing_ack_fails_inside_the_listen_window():
    esp = _disconnected_client()
    esp._send_command = lambda command: True

    started = time.monotonic()
    assert esp.motor_forward(speed=70, duration=3.0) is False
    elapsed = time.monotonic() - started

    assert 0.5 <= elapsed < 1.0


def test_gpio_waits_once_for_the_computed_duration(monkeypatch):
    sleeps = []
    monkeypatch.setattr(gpio_actions.time, "sleep", lambda seconds: sleeps.append(seconds))

    class FakeMotors:
        def move_forward(self, speed=70, duration=0):
            return True

        def turn_left(self, speed=70, duration=0):
            return True

        def turn_right(self, speed=70, duration=0):
            return True

        def stop(self):
            return True

        def is_available(self):
            return True

    monkeypatch.setattr(gpio_actions, "MotorController", lambda *args, **kwargs: FakeMotors())
    actions = gpio_actions.GPIORobotActions(default_speed=70)
    actions.move_forward(30)
    actions.turn_left(45)
    actions.turn_right(90)
    actions.stop()

    assert sleeps == [3.0, 0.5, 1.0]
