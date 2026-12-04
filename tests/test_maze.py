#!/usr/bin/env python3
"""Unit tests for maze grid, 42 pattern, BFS solver, and hex writer."""
from collections import deque
from pathlib import Path
import tempfile
import unittest

from maze.grid import Maze, PATTERN_42
from maze.session import create_session
from maze.solver import solve_maze
from maze.walls import WALL_TO_DELTA, Wall
from maze.writer import write_maze
from parser.config_model import MazeConfig


class TestMaze(unittest.TestCase):
    """Test suite for Maze invariants, solver, writer, and session."""

    def test_initial_grid_all_walls_closed(self) -> None:
        maze = Maze(width=5, height=4, entry=(0, 0), exit_pos=(4, 3))
        self.assertEqual(maze.to_hex_rows(), ["FFFFF"] * 4)

    def test_invalid_dimensions_raise(self) -> None:
        with self.assertRaises(ValueError):
            Maze(width=0, height=5, entry=(0, 0), exit_pos=(1, 1))

    def test_remove_wall_is_symmetric(self) -> None:
        maze = Maze(width=3, height=3, entry=(0, 0), exit_pos=(2, 2))
        maze.remove_wall(0, 0, 1, 0)
        self.assertFalse(maze.has_wall(0, 0, Wall.EAST))
        self.assertFalse(maze.has_wall(1, 0, Wall.WEST))
        self.assertTrue(maze.has_wall(0, 0, Wall.SOUTH))

    def test_remove_wall_non_adjacent_raises(self) -> None:
        maze = Maze(width=3, height=3, entry=(0, 0), exit_pos=(2, 2))
        with self.assertRaises(ValueError):
            maze.remove_wall(0, 0, 2, 0)

    def test_stamp_42_too_small_returns_false(self) -> None:
        maze = Maze(width=10, height=9, entry=(0, 0), exit_pos=(9, 8))
        self.assertFalse(maze.stamp_42())
        self.assertEqual(maze.blocked, set())

    def test_stamp_42_overlap_entry_returns_false(self) -> None:
        maze = Maze(width=11, height=9, entry=(2, 2), exit_pos=(10, 8))
        self.assertFalse(maze.stamp_42())
        self.assertEqual(maze.blocked, set())

    def test_stamp_42_valid_blocks_cells_and_forbids_carving(self) -> None:
        maze = Maze(width=11, height=9, entry=(0, 0), exit_pos=(10, 8))
        self.assertTrue(maze.stamp_42())
        self.assertEqual(len(maze.blocked), len(PATTERN_42))
        for bx, by in maze.blocked:
            self.assertEqual(maze.grid[by][bx], Wall.ALL)
        with self.assertRaises(ValueError):
            maze.remove_wall(1, 2, 2, 2)

    def test_solve_maze_shortest_path(self) -> None:
        maze = Maze(width=2, height=2, entry=(0, 0), exit_pos=(1, 1))
        maze.remove_wall(0, 0, 1, 0)
        maze.remove_wall(1, 0, 1, 1)
        directions, coords = solve_maze(maze)
        self.assertEqual(directions, "ES")
        self.assertEqual(coords, [(0, 0), (1, 0), (1, 1)])

    def test_solve_maze_no_path_raises(self) -> None:
        maze = Maze(width=3, height=3, entry=(0, 0), exit_pos=(2, 2))
        with self.assertRaises(ValueError):
            solve_maze(maze)

    def test_write_maze_output_format(self) -> None:
        maze = Maze(width=2, height=2, entry=(0, 0), exit_pos=(1, 1))
        maze.remove_wall(0, 0, 1, 0)
        maze.remove_wall(1, 0, 1, 1)
        directions, _ = solve_maze(maze)

        with tempfile.TemporaryDirectory() as tmpdir:
            out_file = Path(tmpdir) / "nested" / "maze.txt"
            write_maze(maze, directions, out_file)
            raw_text = out_file.read_text(encoding="utf-8")

        self.assertTrue(raw_text.endswith("\n"))
        self.assertEqual(
            raw_text.splitlines(),
            ["D3", "FE", "", "0,0", "1,1", "ES"],
        )

    def test_generated_maze_coherence_borders_and_connectivity(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg = MazeConfig(
                WIDTH=20,
                HEIGHT=15,
                ENTRY=(0, 0),
                EXIT=(19, 14),
                OUTPUT_FILE=str(Path(tmpdir) / "m.txt"),
                PERFECT=True,
                SEED=42,
            )
            session = create_session(cfg)
            maze = session.maze

            # External borders must remain closed
            for x in range(maze.width):
                self.assertTrue(maze.has_wall(x, 0, Wall.NORTH))
                self.assertTrue(maze.has_wall(x, maze.height - 1, Wall.SOUTH))
            for y in range(maze.height):
                self.assertTrue(maze.has_wall(0, y, Wall.WEST))
                self.assertTrue(maze.has_wall(maze.width - 1, y, Wall.EAST))

            # Neighbor wall symmetry + full connectivity of non-blocked cells
            visited: set[tuple[int, int]] = {maze.entry}
            queue: deque[tuple[int, int]] = deque([maze.entry])
            while queue:
                cx, cy = queue.popleft()
                for wall, (dx, dy) in WALL_TO_DELTA.items():
                    nx, ny = cx + dx, cy + dy
                    if not maze.in_bounds(nx, ny):
                        continue
                    opp = {
                        Wall.NORTH: Wall.SOUTH,
                        Wall.SOUTH: Wall.NORTH,
                        Wall.EAST: Wall.WEST,
                        Wall.WEST: Wall.EAST,
                    }[wall]
                    self.assertEqual(
                        maze.has_wall(cx, cy, wall),
                        maze.has_wall(nx, ny, opp),
                    )
                    if not maze.has_wall(
                        cx, cy, wall
                    ) and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        queue.append((nx, ny))

            expected_reachable = (maze.width * maze.height) - len(maze.blocked)
            self.assertEqual(len(visited), expected_reachable)


if __name__ == "__main__":
    unittest.main()
