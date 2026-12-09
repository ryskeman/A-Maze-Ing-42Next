#!/usr/bin/env python3
"""High-level session manager coordinating maze lifecycle and display state."""
import shutil
import time
from dataclasses import dataclass
from parser.config_model import MazeConfig

from maze.drawer import (
    THEMES,
    ColorTheme,
    next_theme_index,
    random_mixed_theme,
    render_colored_maze,
)

from maze.writer import write_maze
from mazegen import MazeGenerator

SLEEP_TIME = 0.005


@dataclass
class MazeSession:
    """Manage active maze state, solution visibility, and color theme."""
    config: MazeConfig
    theme_idx: int = 0
    show_path: bool = False
    custom_theme: ColorTheme | None = None

    def regenerate(self) -> None:
        """Generate a new maze, solve it, and export it to disk."""
        self.path_coords: set[tuple[int, int]] = set()
        term = shutil.get_terminal_size((120, 40))
        self.fits_screen = (
            (self.config.WIDTH * 4 + 1) <= term.columns
            and (self.config.HEIGHT * 2 + 7) <= term.lines
        )

        if self.fits_screen:
            print("\033[2J\033[H", end="", flush=True)

        self.maze = MazeGenerator(
            width=self.config.WIDTH,
            height=self.config.HEIGHT,
            entry=self.config.ENTRY,
            exit_pos=self.config.EXIT,
            perfect=self.config.PERFECT,
            seed=self.config.SEED,
            algorithm=self.config.ALGORITHM,
            callback_fn=(
                (
                    lambda m: print(
                        self.render_current_maze(m, SLEEP_TIME), flush=True
                    )
                )
                if self.fits_screen
                else None
            ),
        )
        self.path_coords = set(self.maze.solution_coords)
        write_maze(self.maze, self.config.OUTPUT_FILE)

    def toggle_path(self) -> None:
        """Toggle visibility of the solution path on the rendered maze."""
        self.show_path = not self.show_path

    def rotate_colors(self) -> None:
        """Advance to the next available color theme."""
        self.custom_theme = None
        self.theme_idx = next_theme_index(self.theme_idx)

    def randomize_colors(self) -> None:
        """Mix colors randomly across all predefined themes."""
        self.custom_theme = random_mixed_theme()

    def _active_theme(self) -> ColorTheme:
        return self.custom_theme or THEMES[self.theme_idx]

    def render_current_maze(
            self,
            maze: MazeGenerator,
            sleep: float = 0
    ) -> str:
        """Render the maze as an ANSI-colored string."""
        if sleep > 0:
            time.sleep(sleep)
            prefix = "\033[H"
        else:
            prefix = "\033[2J\033[H"

        visible_path = self.path_coords if self.show_path else None
        return prefix + render_colored_maze(
            maze, self._active_theme(), visible_path
        )

    def render(self) -> str:
        """Render the maze as an ANSI-colored string."""
        if not self.fits_screen:
            return (
                "\033[2J\033[H"
                f"Maze ({self.config.WIDTH}x{self.config.HEIGHT}) exceeds "
                "screen size. Please update WIDTH and HEIGHT in config."
            )
        return self.render_current_maze(self.maze)

    @property
    def theme_name(self) -> str:
        """Return the display name of the active color theme."""
        return self._active_theme().name


def create_session(config: MazeConfig) -> MazeSession:
    """Create and initialize a MazeSession from a parsed configuration."""
    session = MazeSession(config=config)
    session.regenerate()
    return session
