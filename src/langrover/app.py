"""Main entry point for LangRover autonomous robot."""

import time
import sys
import os
from pathlib import Path

# Fix encoding for Windows console
if sys.platform == "win32":
    os.system("chcp 65001 > nul")

from dotenv import load_dotenv
load_dotenv()  # loads .env from the project root before Config reads env vars

from langrover.config import Config
from langrover.brain.agent import create_agent, decide_and_act
from langrover.memory import DEFAULT_ROOM_PATH, TracingActions, load_memory, save_memory
from langrover.memory.sketch import RoomMemory
from langrover.skills import SkillRegistry, get_default_skills
from langrover.skills.sight import greet_on_sight
from langrover.world.simulator import read_world_state
from langrover.world.state import WorldState


def run_cycle(
    agent: dict,
    world_state: WorldState,
    latched_kind: str | None,
    memory: RoomMemory | None = None,
    real_sensors: bool = False,
    room_path: Path | None = None,
) -> str | None:
    """Sense into memory, greet or ask the model once, then record what ran.

    A greet cycle does not call the model. The distance check still runs inside
    the skill or the navigation tools. The room file is written only when real
    sensors are on.
    """
    if memory is not None:
        memory.sense(world_state)
    actions = TracingActions(agent["robot_actions"])
    cycle_agent = dict(agent)
    cycle_agent["robot_actions"] = actions
    latched_kind, greeted = greet_on_sight(
        world_state,
        agent["skill_registry"],
        actions,
        latched_kind,
    )
    if not greeted:
        summary = memory.summary() if memory is not None else None
        decide_and_act(cycle_agent, world_state, memory_summary=summary)
    if memory is not None:
        for name, arguments, success in actions.events:
            memory.record_command(name, arguments, success)
        save_memory(memory, room_path or DEFAULT_ROOM_PATH, real_sensors=real_sensors)
    return latched_kind


def main() -> None:
    """Run the LangRover autonomous robot loop."""
    # Load configuration
    config = Config()

    print("=" * 60)
    print("[ROBOT] LangRover - Autonomous Robot Framework")
    print("=" * 60)
    print(f"LLM Provider: {config.LLM_PROVIDER}")
    print(f"Hardware Mode: {'GPIO (Real)' if config.USE_GPIO_ACTIONS else 'CLI (Simulation)'}")
    print(f"Sensors: {'Real Ultrasonic' if config.USE_REAL_SENSORS else 'Simulated'}")
    print(f"Vision: {'Real YOLO' if config.USE_REAL_VISION else 'Mock'}")
    print(f"Simulation Steps: {config.SIMULATION_STEPS}")
    print("=" * 60)
    print()

    # Build skill registry with default built-in skills.
    # Register additional skills here before create_agent() is called.
    skill_registry = SkillRegistry()
    for skill in get_default_skills():
        skill_registry.register(skill)
    print()

    # Initialize robot actions (GPIO or CLI)
    if config.USE_GPIO_ACTIONS:
        try:
            from langrover.actions.gpio_actions import GPIORobotActions
            robot_actions = GPIORobotActions(default_speed=config.DEFAULT_MOTOR_SPEED)
            print("[ACTIONS] Using GPIO hardware control")
        except Exception as e:
            print(f"[WARNING] GPIO actions failed: {e}")
            print("[ACTIONS] Falling back to CLI simulation")
            from langrover.actions.cli_actions import CLIRobotActions
            robot_actions = CLIRobotActions()
    else:
        from langrover.actions.cli_actions import CLIRobotActions
        robot_actions = CLIRobotActions()
        print("[ACTIONS] Using CLI simulation")

    # Create agent
    agent = create_agent(robot_actions, skill_registry, llm_provider=config.LLM_PROVIDER, ollama_model=config.OLLAMA_MODEL)
    room = load_memory(DEFAULT_ROOM_PATH, real_sensors=config.USE_REAL_SENSORS)

    # Main control loop. greeted_kind is the winner already greeted while it stays in view.
    greeted_kind = None
    try:
        for step in range(1, config.SIMULATION_STEPS + 1):
            print(f"\n--- Decision Cycle {step} ---")

            # Read current world state (real sensors or simulated)
            world_state = read_world_state()
            print(f"[SENSORS] {world_state}")

            greeted_kind = run_cycle(
                agent,
                world_state,
                greeted_kind,
                memory=room,
                real_sensors=config.USE_REAL_SENSORS,
                room_path=DEFAULT_ROOM_PATH,
            )

            # Wait before next cycle
            if step < config.SIMULATION_STEPS:
                time.sleep(config.DECISION_CYCLE_DELAY_SECONDS)

        print("\n" + "=" * 60)
        print("[SUCCESS] Simulation complete")
        print("=" * 60)

    except KeyboardInterrupt:
        print("\n\n[WARNING] Interrupted by user")
        robot_actions.stop()
    except Exception as e:
        print(f"\n\n[ERROR] {e}")
        robot_actions.stop()
        raise
    finally:
        # Cleanup GPIO resources if using hardware
        if config.USE_GPIO_ACTIONS and hasattr(robot_actions, 'cleanup'):
            robot_actions.cleanup()


if __name__ == "__main__":
    main()
