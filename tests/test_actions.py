"""CLI action output. No serial port."""

import io
from contextlib import redirect_stdout

from langrover.actions.cli_actions import CLIRobotActions


def _printed(fn) -> str:
    buf = io.StringIO()
    with redirect_stdout(buf):
        fn()
    return buf.getvalue()


def test_cli_actions_print():
    actions = CLIRobotActions()
    forward = _printed(lambda: actions.move_forward(30))
    assert "30" in forward or "forward" in forward.lower()

    left = _printed(lambda: actions.turn_left(45))
    assert "45" in left or "left" in left.lower()

    right = _printed(lambda: actions.turn_right(90))
    assert "90" in right or "right" in right.lower()

    assert _printed(actions.stop).strip()


def test_cli_actions_accept_the_four_commands():
    actions = CLIRobotActions()
    actions.move_forward(50)
    actions.turn_left(45)
    actions.turn_right(45)
    actions.stop()
