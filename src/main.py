#!/usr/bin/env python3
"""
TASKSMITH Main Entry Point

Provides conversational interface for the autonomous operations system.
"""

import argparse
import sys
import time
from pathlib import Path

from .engine import TasksmithEngine


def main():
    """Main entry point for TASKSMITH."""
    parser = argparse.ArgumentParser(description="TASKSMITH - Autonomous Personal Operations System")
    parser.add_argument("--operator-id", default="default", help="Operator identifier")
    parser.add_argument("--data-dir", default="data", help="Data directory")
    parser.add_argument("--auto-cycle", action="store_true", help="Run autonomous cycles automatically")
    parser.add_argument("--cycle-interval", type=int, default=60, help="Autonomous cycle interval in seconds")

    args = parser.parse_args()

    # Ensure data directory exists
    data_dir = Path(args.data_dir)
    data_dir.mkdir(exist_ok=True)

    print("🤖 TASKSMITH - Quietly shaping your day, one honest metric at a time")
    print("=" * 70)
    print(f"Operator ID: {args.operator_id}")
    print(f"Data Directory: {args.data_dir}")
    print("=" * 70)

    try:
        # Initialize the engine
        engine = TasksmithEngine(args.operator_id, args.data_dir)

        print("\nTASKSMITH initialized successfully.")
        print("Current autonomy level: OBSERVE")
        print("\nCommands:")
        print("- Type your messages to interact")
        print("- 'quench' or 'override' to stop all autonomous actions")
        print("- 'status' to see current state")
        print("- 'exit' to quit")
        print()

        if args.auto_cycle:
            print(f"Autonomous cycles enabled (every {args.cycle_interval} seconds)")
            print()

        last_cycle_time = time.time()

        while True:
            try:
                # Handle autonomous cycles if enabled
                if args.auto_cycle and (time.time() - last_cycle_time) > args.cycle_interval:
                    print("\n🤖 Running autonomous cycle...")
                    actions = engine.run_autonomous_cycle()
                    if actions:
                        print("Actions taken:")
                        for action in actions:
                            print(f"  • {action}")
                    else:
                        print("No autonomous actions taken.")
                    print()
                    last_cycle_time = time.time()

                # Get user input
                user_input = input("You: ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("TASKSMITH: Goodbye. Your data has been saved.")
                    break

                # Process the input
                response = engine.process_operator_input(user_input)

                print(f"TASKSMITH: {response}")

                # Show autonomy level if it changed
                current_level = engine.current_autonomy_level.value
                print(f"[Autonomy Level: {current_level}]")
                print()

            except KeyboardInterrupt:
                print("\nTASKSMITH: Interrupted. Saving data...")
                break
            except Exception as e:
                print(f"TASKSMITH: Error processing input - {e}")
                print("Please try again or type 'exit' to quit.")
                print()

    except Exception as e:
        print(f"Critical error initializing TASKSMITH: {e}")
        sys.exit(1)

    # Save final state
    try:
        engine.storage.save_data(engine.data)
        print("Data saved successfully.")
    except Exception as e:
        print(f"Warning: Could not save data - {e}")


def show_welcome():
    """Display welcome message and system information."""
    welcome_text = """
🤖 TASKSMITH - Autonomous Personal Operations System
=====================================================

"Quietly shaping your day, one honest metric at a time"

SYSTEM INTENT:
- Autonomous AI operations manager
- Prioritizes accountability over motivation
- Operates quietly, transparently, and reversibly
- Intervenes only when metrics justify action

CORE RESPONSIBILITIES:
- Planning & structuring workpieces
- Monitoring & state awareness
- Reflection & self-critique
- Adaptive decision-making
- Accountability & escalation

SAFETY BOUNDARIES:
- Never invents goals without permission
- Never removes goals without confirmation
- Never performs financial transactions
- Never modifies external systems without permission
- Always allows manual override

AUTONOMY PROGRESSION:
1. OBSERVE - Passive monitoring
2. SUGGEST - Propose actions with confidence
3. ACT - Execute reversible actions
4. ESCALATE - Trigger heat checks
5. REQUIRE CONFIRMATION - Request approval for irreversible actions

TERMINOLOGY:
- Operator = You (the user)
- Task = Workpiece
- Goal = Blueprint
- Plan = Forge Plan
- Reflection = Tempering
- Metrics = Gauges
- Escalation = Heat Check
- Override = Quench

Type 'help' for available commands or start by creating your first blueprint.
"""
    print(welcome_text)


if __name__ == "__main__":
    main()
