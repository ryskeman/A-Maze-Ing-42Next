#!/usr/bin/env python3
"""Terminal ANSI color themes and colored maze rendering."""
import random
from dataclasses import dataclass
from mazegen import EAST, NORTH, SOUTH, WEST, MazeGenerator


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
        path="\033[48;5;33m",
        pattern_42="\033[38;5;220m",
    ),
    ColorTheme(
        name="Matrix",
        wall="\033[38;5;34m",
        entry="\033[97m",
        exit_pos="\033[91m",
        path="\033[48;5;46m",
        pattern_42="\033[38;5;242m",
    ),
    ColorTheme(
        name="Cyberpunk",
        wall="\033[38;5;201m",
        entry="\033[96m",
        exit_pos="\033[93m",
        path="\033[48;5;199m",
        pattern_42="\033[38;5;99m",
    ),
    ColorTheme(
        name="Amber",
        wall="\033[38;5;222m",
        entry="\033[96m",
        exit_pos="\033[91m",
        path="\033[48;5;208m",
        pattern_42="\033[38;5;167m",
    ),
    ColorTheme(
        name="Crimson",
        wall="\033[38;5;250m",
        entry="\033[92m",
        exit_pos="\033[93m",
        path="\033[48;5;51m",
        pattern_42="\033[38;5;75m",
    ),
)


def next_theme_index(current: int) -> int:
    """Return the next theme index cycling through THEMES."""
    return (current + 1) % len(THEMES)


def render_colored_maze(
    maze: MazeGenerator,
    theme: ColorTheme,
    path: set[tuple[int, int]] | None = None
) -> str:
    """Render the maze grid with ANSI colors for terminal display."""
    def paint(text: str, color: str) -> str:
        return f"{color}{text}{theme.reset}"

    route: set[tuple[int, int]] = set()
    if path is not None:
        route = path | {maze.entry, maze.exit_pos}

    lines: list[str] = []

    for y in range(maze.height):
        top = paint("+", theme.wall)
        for x in range(maze.width):
            if maze.grid[y][x] & NORTH:
                top += paint("---+", theme.wall)
            elif y > 0 and (x, y) in route and (x, y - 1) in route:
                top += paint("   ", theme.path) + paint("+", theme.wall)
            else:
                top += paint("   +", theme.wall)
        lines.append(top)

        mid = paint("", theme.wall)
        for x in range(maze.width):
            if maze.grid[y][x] & WEST:
                mid += paint("|", theme.wall)
            elif x > 0 and (x, y) in route and (x - 1, y) in route:
                mid += paint(" ", theme.path)
            else:
                mid += paint(" ", theme.wall)

            if (x, y) == maze.entry:
                mid += paint(" E ", theme.entry)
            elif (x, y) == maze.exit_pos:
                mid += paint(" X ", theme.exit_pos)
            elif (x, y) in maze.blocked:
                mid += paint("###", theme.pattern_42)
            elif path is not None and (x, y) in path:
                mid += paint("   ", theme.path)
            else:
                mid += paint("   ", theme.wall)

        if maze.grid[y][maze.width - 1] & EAST:
            mid += paint("|", theme.wall)
        else:
            mid += paint(" ", theme.wall)
        lines.append(mid)

    bottom = paint("+", theme.wall)
    for x in range(maze.width):
        if maze.grid[maze.height - 1][x] & SOUTH:
            bottom += paint("---+", theme.wall)
        else:
            bottom += paint("   +", theme.wall)
    lines.append(bottom)

    return "\n".join(lines)


def random_mixed_theme() -> ColorTheme:
    """Build a ColorTheme by randomly mixing colors from existing themes."""
    wall = random.choice(THEMES).wall
    path_choices = [t.path for t in THEMES if t.path != wall]
    return ColorTheme(
        name="Random Mix",
        wall=wall,
        entry=random.choice(THEMES).entry,
        exit_pos=random.choice(THEMES).exit_pos,
        path=random.choice(path_choices or [THEMES[0].path]),
        pattern_42=random.choice(THEMES).pattern_42,
    )
