#!/usr/bin/env python3
"""High-level session manager coordinating maze lifecycle and display state."""
from dataclasses import dataclass
import random
import sys

from maze.drawer import THEMES, next_theme_index, render_colored_maze
from maze.solver import solve_maze
from maze.writer import write_maze
from maze.grid import Maze
from maze.walls import DELTA_TO_WALLS
from parser.config_model import MazeConfig


def _build_stub_maze(config: MazeConfig, seed: int | None) -> Maze:
    """Generate a temporary DFS maze respecting the 42 pattern."""
    maze = Maze(config.WIDTH, config.HEIGHT, config.ENTRY, config.EXIT)
    if not maze.stamp_42():
        print(
            "Error: Maze size or entry/exit position does not allow "
            "the '42' pattern.",
            file=sys.stderr,
        )
    rand_seed = random.Random(seed)

    visited: set[tuple[int, int]] = set(maze.blocked)
    visited.add(maze.entry)

    stack: list[tuple[int, int]] = [maze.entry]

    while stack:
        cx, cy = stack[-1]

        neighbors: list[tuple[int, int]] = []
        for dx, dy in DELTA_TO_WALLS:
            nx, ny = cx + dx, cy + dy
            if maze.in_bounds(nx, ny) and (nx, ny) not in visited:
                neighbors.append((nx, ny))

        if neighbors:
            nx, ny = rand_seed.choice(neighbors)
            maze.remove_wall(cx, cy, nx, ny)
            visited.add((nx, ny))
            stack.append((nx, ny))
        else:
            stack.pop()

    return maze


@dataclass
class MazeSession:
    """Manage active maze state, solution visibility, and color theme."""
    config: MazeConfig
    maze: Maze
    path_coords: set[tuple[int, int]]
    theme_idx: int = 0
    show_path: bool = False

    def regenerate(self, seed: int | None = None) -> None:
        """Generate a new maze, solve it, and export it to disk."""
        self.maze = _build_stub_maze(self.config, seed)
        solution, coords = solve_maze(self.maze)
        self.path_coords = set(coords)
        write_maze(self.maze, solution, self.config.OUTPUT_FILE)

    def toggle_path(self) -> None:
        """Toggle visibility of the solution path on the rendered maze."""
        self.show_path = not self.show_path

    def rotate_colors(self) -> None:
        """Advance to the next available color theme."""
        self.theme_idx = next_theme_index(self.theme_idx)

    def render(self) -> str:
        """Render the maze as an ANSI-colored string."""
        visible_path = self.path_coords if self.show_path else None
        return render_colored_maze(
            self.maze, THEMES[self.theme_idx], visible_path
        )

    @property
    def theme_name(self) -> str:
        """Return the display name of the active color theme."""
        return THEMES[self.theme_idx].name


def create_session(config: MazeConfig) -> MazeSession:
    """Create and initialize a MazeSession from a parsed configuration."""
    maze = Maze(config.WIDTH, config.HEIGHT, config.ENTRY, config.EXIT)

    session = MazeSession(config, maze, path_coords=set())
    session.regenerate(seed=config.SEED)

    return session
