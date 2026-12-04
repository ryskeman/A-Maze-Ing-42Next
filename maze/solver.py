#!/usr/bin/env python3
"""Breadth-first search pathfinder for solving generated mazes."""
from collections import deque
from maze.grid import Maze
from maze.walls import WALL_TO_CHAR, WALL_TO_DELTA


def solve_maze(maze: Maze) -> tuple[str, list[tuple[int, int]]]:
    """Find the shortest path from entry to exit using Breadth-First Search.

    Args:
        maze: The Maze instance to solve.

    Returns:
        A tuple containing the cardinal direction string (N, E, S, W) and the
        ordered list of (x, y) cell coordinates from entry to exit.

    Raises:
        ValueError: If entry or exit is out of bounds, or no valid path exists.
    """
    start = maze.entry
    goal = maze.exit_pos

    if not maze.in_bounds(*start) or not maze.in_bounds(*goal):
        raise ValueError("Start or Goal are not in maze bounds")

    queue: deque[tuple[int, int]] = deque([start])
    visited: set[tuple[int, int]] = {start}
    came_from: dict[tuple[int, int], tuple[tuple[int, int], str]] = {}

    while queue:

        cx, cy = queue.popleft()
        if (cx, cy) == goal:
            return _reconstruct_path(start, goal, came_from)
        for wall, (dx, dy) in WALL_TO_DELTA.items():

            if maze.has_wall(cx, cy, wall):
                continue

            nx, ny = cx + dx, cy + dy
            if not maze.in_bounds(nx, ny) or (nx, ny) in visited:
                continue

            visited.add((nx, ny))
            came_from[(nx, ny)] = ((cx, cy), WALL_TO_CHAR[wall])
            queue.append((nx, ny))

    raise ValueError("No valid path exists between entry and exit")


def _reconstruct_path(
    start: tuple[int, int],
    goal: tuple[int, int],
    came_from: dict[tuple[int, int], tuple[tuple[int, int], str]]
) -> tuple[str, list[tuple[int, int]]]:
    """Rebuild the shortest path from goal back to start using parent links.

    Args:
        start: Starting (x, y) coordinates.
        goal: Destination (x, y) coordinates.
        came_from: Mapping of each visited cell to its parent cell and step
            direction character.

    Returns:
        A tuple with the forward direction string and the ordered list of
        coordinates from start to goal.
    """
    directions: list[str] = []
    cells: list[tuple[int, int]] = [goal]
    curr = goal

    while curr != start:
        prev_cell, step_char = came_from[curr]
        directions.append(step_char)
        cells.append(prev_cell)
        curr = prev_cell

    directions.reverse()
    cells.reverse()

    return ("".join(directions), cells)
