#!/usr/bin/env python3
"""High-level session manager coordinating maze lifecycle and display state."""
from dataclasses import dataclass

from maze.drawer import THEMES, next_theme_index, render_colored_maze
from maze.writer import write_maze
from mazegen import MazeGenerator
from parser.config_model import MazeConfig


@dataclass
class MazeSession:
    """Manage active maze state, solution visibility, and color theme."""
    config: MazeConfig
    maze: MazeGenerator
    path_coords: set[tuple[int, int]]
    theme_idx: int = 0
    show_path: bool = False

    def regenerate(self, seed: int | None = None) -> None:
        """Generate a new maze, solve it, and export it to disk."""
        self.maze = MazeGenerator(
            width=self.config.WIDTH,
            height=self.config.HEIGHT,
            entry=self.config.ENTRY,
            exit_pos=self.config.EXIT,
            perfect=self.config.PERFECT,
            seed=seed,
        )
        self.path_coords = set(self.maze.solution_coords)
        write_maze(self.maze, self.config.OUTPUT_FILE)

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
    maze = MazeGenerator(
        width=config.WIDTH,
        height=config.HEIGHT,
        entry=config.ENTRY,
        exit_pos=config.EXIT,
        perfect=config.PERFECT,
        seed=config.SEED,
    )
    session = MazeSession(
        config=config,
        maze=maze,
        path_coords=set(maze.solution_coords),
    )
    write_maze(maze, config.OUTPUT_FILE)
    return session
