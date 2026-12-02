#!/usr/bin/env python3
"""Terminal ANSI color themes and colored maze rendering."""
from maze.grid import Maze
from maze.walls import Wall
from dataclasses import dataclass


@dataclass(frozen=True)
class ColorTheme:
    """ANSI color palette for rendering maze elements."""
    name: str
    wall: str
    entry: str
    exit_pos: str
    path: str
    pattern_42: str
    reset: str = "\033[0m"


THEMES: tuple[ColorTheme, ...] = (
    ColorTheme(
        name="Classic",
        wall="\033[97m",
        entry="\033[92m",
        exit_pos="\033[91m",
        path="\033[93m",
        pattern_42="\033[96m",
    ),
    ColorTheme(
        name="Matrix",
        wall="\033[32m",
        entry="\033[97m",
        exit_pos="\033[91m",
        path="\033[92m",
        pattern_42="\033[90m",
    ),
    ColorTheme(
        name="Cyberpunk",
        wall="\033[95m",
        entry="\033[96m",
        exit_pos="\033[93m",
        path="\033[92m",
        pattern_42="\033[94m",
    ),
    ColorTheme(
        name="Amber",
        wall="\033[33m",
        entry="\033[96m",
        exit_pos="\033[91m",
        path="\033[97m",
        pattern_42="\033[95m",
    ),
)


def next_theme_index(current: int) -> int:
    """Return the next theme index cycling through THEMES."""
    return (current + 1) % len(THEMES)


def render_colored_maze(
    maze: Maze,
    theme: ColorTheme,
    path: set[tuple[int, int]] | None = None
) -> str:
    """Render the maze grid with ANSI colors for terminal display."""
    def paint(text: str, color: str) -> str:
        return f"{color}{text}{theme.reset}"

    lines: list[str] = []

    for y in range(maze.height):
        top = paint("+", theme.wall)
        for x in range(maze.width):
            if maze.has_wall(x, y, Wall.NORTH):
                top += paint("---+", theme.wall)
            else:
                top += paint("   +", theme.wall)
        lines.append(top)

        mid = paint("", theme.wall)
        for x in range(maze.width):
            if maze.has_wall(x, y, Wall.WEST):
                mid += paint("|", theme.wall)
            else:
                mid += paint(" ", theme.wall)

            if (x, y) == maze.entry:
                mid += paint(" E ", theme.entry)
            elif (x, y) == maze.exit_pos:
                mid += paint(" X ", theme.exit_pos)
            elif (x, y) in maze.blocked:
                mid += paint("###", theme.pattern_42)
            elif path is not None and (x, y) in path:
                mid += paint(" · ", theme.path)
            else:
                mid += paint("   ", theme.wall)

        if maze.has_wall(maze.width - 1, y, Wall.EAST):
            mid += paint("|", theme.wall)
        else:
            mid += paint(" ", theme.wall)
        lines.append(mid)

    bottom = paint("+", theme.wall)
    for x in range(maze.width):
        if maze.has_wall(x, maze.height - 1, Wall.SOUTH):
            bottom += paint("---+", theme.wall)
        else:
            bottom += paint("   +", theme.wall)
    lines.append(bottom)

    return "\n".join(lines)
