#!/usr/bin/env python3
"""Entry point for the A-Maze-Ing maze generator application."""
import shutil
import sys
from parser import ConfigError, parse_config
from maze import create_session


def main() -> None:
    """Run the interactive A-Maze-Ing terminal application.

    Loads and validates the configuration file passed via sys.argv, initializes
    a maze session, and runs the interactive display menu until the user quits.
    """
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>", file=sys.stderr)
        sys.exit(1)

    try:
        config = parse_config(sys.argv[1])
    except ConfigError as err:
        print(err, file=sys.stderr)
        sys.exit(1)

    try:
        session = create_session(config)
    except (ValueError, OSError) as err:
        print(err, file=sys.stderr)
        sys.exit(1)
    finally:
        print("\033[?7h", end="", flush=True)

    status_msg = ""
    while True:
        print("\033[?7l", end="", flush=True)
        try:
            print(session.render())
        finally:
            print("\033[?7h", end="", flush=True)

        print("1. Regenerate a new maze")
        path_status = "ON" if session.show_path else "OFF"
        print(
            f"2. Show/Hide path from entry to exit {path_status}"
        )
        print(f"3. Rotate maze colors current: {session.theme_name}")
        print("4. Quit")

        cols = shutil.get_terminal_size((120, 40)).columns
        if config.WIDTH * 4 + 1 > cols:
            print(
                "Note: Maze wider than window "
                "(press Ctrl+- and Enter to refresh)."
            )

        if status_msg:
            print(status_msg)
            status_msg = ""

        try:
            choice = input("Choice (1-4): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
            break

        if choice == "1":
            print("\033[?7l", end="", flush=True)
            try:
                session.regenerate()
            except (ValueError, OSError) as err:
                print(err, file=sys.stderr)
            finally:
                print("\033[?7h", end="", flush=True)
        elif choice == "2":
            session.toggle_path()
        elif choice == "3":
            session.rotate_colors()
        elif choice == "4":
            break
        else:
            status_msg = "Invalid option. Please enter number between 1 and 4."


if __name__ == "__main__":
    main()
