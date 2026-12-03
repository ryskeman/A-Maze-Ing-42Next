#!/usr/bin/env python3
"""Hexadecimal file exporter for generated mazes and their solutions."""
from pathlib import Path
from mazegen import MazeGenerator


def write_maze(maze: MazeGenerator, filepath: str | Path) -> None:
    """Export a maze grid and its solution path to a text file.

    Args:
        maze: The MazeGenerator instance to serialize.
        filepath: Destination file path where the output will be written.
    """
    lines: list[str] = maze.to_hex_rows()
    lines.append("")
    lines.append(f"{maze.entry[0]},{maze.entry[1]}")
    lines.append(f"{maze.exit_pos[0]},{maze.exit_pos[1]}")
    lines.append(maze.solution)

    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
