#!/usr/bin/env python3
"""Hexadecimal file exporter for generated mazes and their solutions."""
from pathlib import Path
from maze.grid import Maze


def write_maze(maze: Maze, solution: str, filepath: str | Path) -> None:
    """Export a maze grid and its solution path to a text file.

    Args:
        maze: The Maze instance to serialize.
        solution: Cardinal direction string (N, E, S, W) from entry to exit.
        filepath: Destination file path where the output will be written.
    """
    lines: list[str] = maze.to_hex_rows()
    lines.append("")

    lines.append(f"{maze.entry[0]},{maze.entry[1]}")
    lines.append(f"{maze.exit_pos[0]},{maze.exit_pos[1]}")
    lines.append(solution)

    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
