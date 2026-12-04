#!/usr/bin/env python3
"""Unit tests for configuration file preprocessing and Pydantic validation."""
from pathlib import Path
import tempfile
import unittest

from parser import ConfigError, parse_config


class TestParser(unittest.TestCase):
    """Test suite for parse_config and MazeConfig validation rules."""

    def _write_temp(self, content: str) -> str:
        tmp = tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", encoding="utf-8", delete=False
        )
        tmp.write(content)
        tmp.close()
        self.addCleanup(lambda: Path(tmp.name).unlink(missing_ok=True))
        return tmp.name

    def test_valid_full_config(self) -> None:
        path = self._write_temp(
            """
            # Full valid configuration
            WIDTH = 20
            HEIGHT = 15
            ENTRY = 0,0
            EXIT = 19,14
            OUTPUT_FILE = maze.txt
            PERFECT = True
            SEED = 42
            """
        )
        cfg = parse_config(path)
        self.assertEqual(cfg.WIDTH, 20)
        self.assertEqual(cfg.HEIGHT, 15)
        self.assertEqual(cfg.ENTRY, (0, 0))
        self.assertEqual(cfg.EXIT, (19, 14))
        self.assertEqual(cfg.OUTPUT_FILE, "maze.txt")
        self.assertTrue(cfg.PERFECT)
        self.assertEqual(cfg.SEED, 42)

    def test_defaults_perfect_false_and_seed_none(self) -> None:
        path = self._write_temp(
            """
            WIDTH=12
            HEIGHT=10
            ENTRY=1,1
            EXIT=10,8
            OUTPUT_FILE=out.txt
            SEED=
            """
        )
        cfg = parse_config(path)
        self.assertFalse(cfg.PERFECT)
        self.assertIsNone(cfg.SEED)

    def test_missing_file_raises_config_error(self) -> None:
        with self.assertRaises(ConfigError):
            parse_config("/nonexistent/path/config_missing.txt")

    def test_missing_mandatory_key_raises_config_error(self) -> None:
        path = self._write_temp(
            """
            WIDTH=20
            HEIGHT=15
            ENTRY=0,0
            EXIT=19,14
            """
        )
        with self.assertRaises(ConfigError):
            parse_config(path)

    def test_missing_equals_raises_config_error(self) -> None:
        path = self._write_temp("WIDTH 20\nHEIGHT=15\n")
        with self.assertRaises(ConfigError):
            parse_config(path)

    def test_duplicate_key_raises_config_error(self) -> None:
        path = self._write_temp(
            """
            WIDTH=20
            WIDTH=25
            HEIGHT=15
            ENTRY=0,0
            EXIT=1,1
            OUTPUT_FILE=maze.txt
            """
        )
        with self.assertRaises(ConfigError):
            parse_config(path)

    def test_unknown_key_forbidden(self) -> None:
        path = self._write_temp(
            """
            WIDTH=20
            HEIGHT=15
            ENTRY=0,0
            EXIT=1,1
            OUTPUT_FILE=maze.txt
            ALGORITHM=DFS
            """
        )
        with self.assertRaises(ConfigError):
            parse_config(path)

    def test_non_positive_dimensions_rejected(self) -> None:
        for bad_dims in ("WIDTH=0\nHEIGHT=10", "WIDTH=10\nHEIGHT=-3"):
            path = self._write_temp(
                f"{bad_dims}\nENTRY=0,0\nEXIT=1,1\nOUTPUT_FILE=maze.txt\n"
            )
            with self.assertRaises(ConfigError):
                parse_config(path)

    def test_out_of_bounds_entry_or_exit_rejected(self) -> None:
        path = self._write_temp(
            """
            WIDTH=10
            HEIGHT=10
            ENTRY=10,0
            EXIT=5,5
            OUTPUT_FILE=maze.txt
            """
        )
        with self.assertRaises(ConfigError):
            parse_config(path)

    def test_equal_entry_and_exit_rejected(self) -> None:
        path = self._write_temp(
            """
            WIDTH=10
            HEIGHT=10
            ENTRY=3,4
            EXIT=3,4
            OUTPUT_FILE=maze.txt
            """
        )
        with self.assertRaises(ConfigError):
            parse_config(path)

    def test_invalid_coordinate_format_rejected(self) -> None:
        path = self._write_temp(
            """
            WIDTH=10
            HEIGHT=10
            ENTRY=0,0,0
            EXIT=5,5
            OUTPUT_FILE=maze.txt
            """
        )
        with self.assertRaises(ConfigError):
            parse_config(path)


if __name__ == "__main__":
    unittest.main()
