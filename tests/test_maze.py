#!/usr/bin/env python3
"""Unit tests for MazeGenerator, hex writer, and session lifecycle."""
from collections import deque
from pathlib import Path
import tempfile
import unittest

from maze.session import create_session
from maze.writer import write_maze
from mazegen import (
    ALL_WALLS,
    DIRECTIONS,
    EAST,
    MazeGenerator,
    NORTH,
    PATTERN_42,
    SOUTH,
    WEST,
)
from parser.config_model import MazeConfig


class TestMaze(unittest.TestCase):
    """Test suite for MazeGenerator invariants, writer, and session."""

    def test_invalid_parameters_raise(self) -> None:
        with self.assertRaises(ValueError):
            MazeGenerator(width=0, height=5, entry=(0, 0), exit_pos=(1, 1))
        with self.assertRaises(ValueError):
            MazeGenerator(width=5, height=5, entry=(5, 0), exit_pos=(1, 1))
        with self.assertRaises(ValueError):
            MazeGenerator(width=5, height=5, entry=(2, 2), exit_pos=(2, 2))

    def test_stamp_42_too_small_skips_pattern(self) -> None:
        gen = MazeGenerator(
            width=8, height=8, entry=(0, 0), exit_pos=(7, 7), perfect=True
        )
        self.assertEqual(gen.blocked, set())

    def test_stamp_42_overlap_entry_skips_pattern(self) -> None:
        gen = MazeGenerator(
            width=11, height=9, entry=(2, 2), exit_pos=(10, 8), perfect=True
        )
        self.assertEqual(gen.blocked, set())

    def test_stamp_42_valid_blocks_cells(self) -> None:
        gen = MazeGenerator(
            width=11, height=9, entry=(0, 0), exit_pos=(10, 8), perfect=True
        )
        self.assertEqual(len(gen.blocked), len(PATTERN_42))
        for bx, by in gen.blocked:
            self.assertEqual(gen.grid[by][bx], ALL_WALLS)

    def test_write_maze_output_format(self) -> None:
        gen = MazeGenerator(
            width=2, height=2, entry=(0, 0), exit_pos=(1, 1), perfect=True
        )
        gen.grid = [
            [ALL_WALLS & ~EAST, ALL_WALLS & ~WEST & ~SOUTH],
            [ALL_WALLS, ALL_WALLS & ~NORTH],
        ]
        gen.solution = "ES"

        with tempfile.TemporaryDirectory() as tmpdir:
            out_file = Path(tmpdir) / "nested" / "maze.txt"
            write_maze(gen, out_file)
            raw_text = out_file.read_text(encoding="utf-8")

        self.assertTrue(raw_text.endswith("\n"))
        self.assertEqual(
            raw_text.splitlines(),
            ["D3", "FE", "", "0,0", "1,1", "ES"],
        )

    def test_perfect_maze_coherence_and_connectivity(self) -> None:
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

            for x in range(maze.width):
                self.assertTrue(maze.has_wall(x, 0, NORTH))
                self.assertTrue(maze.has_wall(x, maze.height - 1, SOUTH))
            for y in range(maze.height):
                self.assertTrue(maze.has_wall(0, y, WEST))
                self.assertTrue(maze.has_wall(maze.width - 1, y, EAST))

            visited: set[tuple[int, int]] = {maze.entry}
            queue: deque[tuple[int, int]] = deque([maze.entry])
            while queue:
                cx, cy = queue.popleft()
                for _, dx, dy, wall, opp in DIRECTIONS:
                    nx, ny = cx + dx, cy + dy
                    if not maze.in_bounds(nx, ny):
                        continue
                    self.assertEqual(
                        maze.has_wall(cx, cy, wall),
                        maze.has_wall(nx, ny, opp),
                    )
                    if (
                        not maze.has_wall(cx, cy, wall)
                        and (nx, ny) not in visited
                    ):
                        visited.add((nx, ny))
                        queue.append((nx, ny))

            expected_reachable = (maze.width * maze.height) - len(maze.blocked)
            self.assertEqual(len(visited), expected_reachable)

    def test_imperfect_maze_no_open_3x3(self) -> None:
        gen = MazeGenerator(
            width=15,
            height=15,
            entry=(0, 0),
            exit_pos=(14, 14),
            perfect=False,
            seed=42,
        )
        self.assertFalse(gen._has_open_3x3())
        self.assertGreater(len(gen.solution), 0)

    def test_seed_reproducibility(self) -> None:
        gen1 = MazeGenerator(
            width=15, height=12, entry=(0, 0), exit_pos=(14, 11),
            perfect=True, seed=12345,
        )
        gen2 = MazeGenerator(
            width=15, height=12, entry=(0, 0), exit_pos=(14, 11),
            perfect=True, seed=12345,
        )
        gen3 = MazeGenerator(
            width=15, height=12, entry=(0, 0), exit_pos=(14, 11),
            perfect=True, seed=99999,
        )
        self.assertEqual(gen1.grid, gen2.grid)
        self.assertEqual(gen1.solution, gen2.solution)
        self.assertNotEqual(gen1.grid, gen3.grid)

    def test_perfect_mode_has_no_loops(self) -> None:
        gen = MazeGenerator(
            width=20, height=15, entry=(0, 0), exit_pos=(19, 14),
            perfect=True, seed=42,
        )
        reachable = (gen.width * gen.height) - len(gen.blocked)
        open_passages = 0
        for y in range(gen.height):
            for x in range(gen.width):
                if not (gen.grid[y][x] & EAST):
                    open_passages += 1
                if not (gen.grid[y][x] & SOUTH):
                    open_passages += 1
        self.assertEqual(open_passages, reachable - 1)

    def test_imperfect_mode_has_loops_and_connectivity(self) -> None:
        gen = MazeGenerator(
            width=20, height=15, entry=(0, 0), exit_pos=(19, 14),
            perfect=False, seed=42,
        )
        reachable = (gen.width * gen.height) - len(gen.blocked)
        open_passages = 0
        for y in range(gen.height):
            for x in range(gen.width):
                if not (gen.grid[y][x] & EAST):
                    open_passages += 1
                if not (gen.grid[y][x] & SOUTH):
                    open_passages += 1
        self.assertGreater(open_passages, reachable - 1)
        self.assertFalse(gen._has_open_3x3())

    def test_solution_path_is_valid_walk(self) -> None:
        gen = MazeGenerator(
            width=20, height=15, entry=(0, 0), exit_pos=(19, 14),
            perfect=True, seed=7,
        )
        move_map = {
            "N": (0, -1, NORTH),
            "E": (1, 0, EAST),
            "S": (0, 1, SOUTH),
            "W": (-1, 0, WEST),
        }
        cx, cy = gen.entry
        self.assertEqual(gen.solution_coords[0], gen.entry)
        for step, expected_coord in zip(
            gen.solution, gen.solution_coords[1:]
        ):
            dx, dy, wall = move_map[step]
            self.assertFalse(gen.has_wall(cx, cy, wall))
            cx, cy = cx + dx, cy + dy
            self.assertTrue(gen.in_bounds(cx, cy))
            self.assertNotIn((cx, cy), gen.blocked)
            self.assertEqual((cx, cy), expected_coord)
        self.assertEqual((cx, cy), gen.exit_pos)


if __name__ == "__main__":
    unittest.main()
