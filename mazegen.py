#!/usr/bin/env python3
"""Reusable standalone maze generation module (`mazegen`).

Example:
    >>> from mazegen import MazeGenerator
    >>> gen = MazeGenerator(
    ...     width=20,
    ...     height=15,
    ...     entry=(0, 0),
    ...     exit_pos=(19, 14),
    ...     perfect=True,
    ...     seed=42,
    ... )
"""
import random
import sys
from collections import deque
from typing import Any, Callable

NORTH: int = 1
EAST: int = 2
SOUTH: int = 4
WEST: int = 8
ALL_WALLS: int = NORTH | EAST | SOUTH | WEST

DIRECTIONS: tuple[tuple[str, int, int, int, int], ...] = (
    ("N", 0, -1, NORTH, SOUTH),
    ("E", 1, 0, EAST, WEST),
    ("S", 0, 1, SOUTH, NORTH),
    ("W", -1, 0, WEST, EAST),
)

"""
7x5 bitmap offsets forming the '42' pattern centered in the maze:

    #···###
    #·····#
    ###·###
    ··#·#··
    ··#·###
"""
PATTERN_42: tuple[tuple[int, int], ...] = (
    (0, 0), (4, 0), (5, 0), (6, 0),
    (0, 1), (6, 1),
    (0, 2), (1, 2), (2, 2), (4, 2), (5, 2), (6, 2),
    (2, 3), (4, 3),
    (2, 4), (4, 4), (5, 4), (6, 4),
)


class RandomGen:
    instance: random.Random | None = None

    @classmethod
    def create(cls, seed: int | None) -> random.Random:
        if cls.instance is None:
            cls.instance = random.Random(seed)
        elif seed is not None:
            cls.instance.seed(seed)
        return cls.instance


class MazeGenerator:
    """Procedural 2D maze generator and shortest-path solver."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit_pos: tuple[int, int],
        perfect: bool = False,
        seed: int | None = None,
        algorithm: str = "dfs",
        callback_fn: Callable[["MazeGenerator"], Any] | None = None,
    ) -> None:
        """Initialize parameters and generate the maze.

        Args:
            width: Number of columns in the maze (must be > 0).
            height: Number of rows in the maze (must be > 0).
            entry: Coordinates (x, y) of the maze entrance.
            exit_pos: Coordinates (x, y) of the maze exit.
            perfect: True for a single-solution maze; False for multi-path.
            seed: Optional integer seed for reproducible generation.

        Raises:
            ValueError: If dimensions are <= 0, coordinates are out of
                bounds, or entry equals exit_pos.
        """
        if width <= 0 or height <= 0:
            raise ValueError("Error: Width and heigth must be greater than 0.")

        if not (0 <= entry[0] < width and 0 <= entry[1] < height):
            raise ValueError("Error: Entry coordinates must be in limits.")

        if not (0 <= exit_pos[0] < width and 0 <= exit_pos[1] < height):
            raise ValueError("Error: Exit coordinates must be in limits.")

        if entry == exit_pos:
            raise ValueError("Error: Entry and exit must be different.")

        normalized_algo = algorithm.strip().lower()
        if normalized_algo not in ("dfs", "prim"):
            raise ValueError("Error: Algorithm must be 'dfs' or 'prim'.")

        self.width: int = width
        self.height: int = height
        self.entry: tuple[int, int] = entry
        self.exit_pos: tuple[int, int] = exit_pos
        self.perfect: bool = perfect
        self.seed: int | None = seed
        self.algorithm: str = normalized_algo

        if callback_fn is not None:
            self.callback_fn: Callable[[MazeGenerator], Any] = callback_fn
        else:
            self.callback_fn = lambda _: None

        self.grid: list[list[int]] = []
        self.blocked: set[tuple[int, int]] = set()
        self.solution: str = ""
        self.solution_coords: list[tuple[int, int]] = []

        self.generate(seed=seed)

    def generate(self, seed: int | None = None) -> None:
        """Generate (or regenerate) the maze and compute its shortest path."""
        if seed is not None:
            self.seed = seed

        self.rand_gen: random.Random = RandomGen.create(seed)
        self.grid = [
            [ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)
        ]
        self.blocked = set()

        if not self._stamp_42():
            print(
                "Error: Maze size or entry/exit position does not allow "
                "the '42' pattern.",
                file=sys.stderr,
            )

        if self.algorithm == "prim":
            self._carve_prim()
        else:
            self._carve_spanning_tree()

        if not self.perfect:
            self._braid_maze()

        self.solution, self.solution_coords = self._solve_bfs()

    def in_bounds(self, x: int, y: int) -> bool:
        """Return True if (x, y) lies inside the grid boundaries."""
        return 0 <= x < self.width and 0 <= y < self.height

    def has_wall(self, x: int, y: int, wall: int) -> bool:
        """Return True if the specified wall bitmask is present at (x, y)."""
        if not self.in_bounds(x, y):
            raise ValueError("Coordinates out of bounds")
        return bool(self.grid[y][x] & wall)

    def to_hex_rows(self) -> list[str]:
        """Return maze rows encoded as uppercase hexadecimal strings."""
        return [
            "".join(format(int(cell), "X") for cell in row)
            for row in self.grid
        ]

    def render_ascii(self, path: set[tuple[int, int]] | None = None) -> str:
        """Render the maze grid as an ASCII string for terminal display.

        Args:
            path: Optional set of (x, y) coordinates to mark as the solution.

        Returns:
            Multiline string representing walls, entry, exit, and blocked
            cells.
        """
        lines: list[str] = []

        for y in range(self.height):
            top = "+"
            for x in range(self.width):
                if self.has_wall(x, y, NORTH):
                    top += "---+"
                else:
                    top += "   +"
            lines.append(top)

            mid = ""
            for x in range(self.width):
                if self.has_wall(x, y, WEST):
                    mid += "|"
                else:
                    mid += " "

                if (x, y) == self.entry:
                    mid += " E "
                elif (x, y) == self.exit_pos:
                    mid += " X "
                elif (x, y) in self.blocked:
                    mid += "###"
                elif path is not None and (x, y) in path:
                    mid += " · "
                else:
                    mid += "   "

            if self.has_wall(self.width - 1, y, EAST):
                mid += "|"
            else:
                mid += " "
            lines.append(mid)

        bottom = "+"
        for x in range(self.width):
            if self.has_wall(x, self.height - 1, SOUTH):
                bottom += "---+"
            else:
                bottom += "   +"
        lines.append(bottom)

        return "\n".join(lines)

    def _stamp_42(self) -> bool:
        """Stamp the centered 7x5 '42' obstacle pattern into blocked cells."""
        min_w = 9 if self.perfect else 11
        min_h = 7 if self.perfect else 9
        if self.width < min_w or self.height < min_h:
            return False

        start_x = (self.width - 7) // 2
        start_y = (self.height - 5) // 2

        cells = {(start_x + dx, start_y + dy) for dx, dy in PATTERN_42}
        if self.entry in cells or self.exit_pos in cells:
            return False

        self.blocked = cells
        return True

    def _carve_spanning_tree(self) -> None:
        visited: set[tuple[int, int]] = set(self.blocked)
        visited.add(self.entry)
        stack: list[tuple[int, int]] = [self.entry]

        while stack:
            cx, cy = stack[-1]
            candidates: list[tuple[int, int, int, int]] = []
            for _, dx, dy, wall, opp in DIRECTIONS:
                nx, ny = cx + dx, cy + dy
                if (
                    0 <= nx < self.width
                    and 0 <= ny < self.height
                    and (nx, ny) not in visited
                ):
                    candidates.append((nx, ny, wall, opp))

            if candidates:
                nx, ny, wall, opp = self.rand_gen.choice(candidates)
                self.grid[cy][cx] &= ~wall
                self.grid[ny][nx] &= ~opp
                visited.add((nx, ny))
                stack.append((nx, ny))
                self.callback_fn(self)
            else:
                stack.pop()
            # self.callback_fn(self)

    def _carve_prim(self) -> None:
        """Carve a spanning tree using Randomized Prim's algorithm."""
        visited: set[tuple[int, int]] = set(self.blocked)
        visited.add(self.entry)
        frontier: list[tuple[int, int, int, int, int, int]] = []

        for _, dx, dy, wall, opp in DIRECTIONS:
            nx, ny = self.entry[0] + dx, self.entry[1] + dy
            if self.in_bounds(nx, ny) and (nx, ny) not in visited:
                frontier.append(
                    (self.entry[0], self.entry[1], nx, ny, wall, opp)
                )

        while frontier:
            idx = self.rand_gen.randrange(len(frontier))
            cx, cy, nx, ny, wall, opp = frontier.pop(idx)
            if (nx, ny) in visited:
                continue

            self.grid[cy][cx] &= ~wall
            self.grid[ny][nx] &= ~opp
            visited.add((nx, ny))
            self.callback_fn(self)

            for _, dx, dy, n_wall, n_opp in DIRECTIONS:
                nnx, nny = nx + dx, ny + dy
                if self.in_bounds(nnx, nny) and (nnx, nny) not in visited:
                    frontier.append((nx, ny, nnx, nny, n_wall, n_opp))

    def _has_open_3x3(self) -> bool:
        """Return True if any 3x3 subgrid has all internal walls removed."""
        for top_y in range(self.height - 2):
            for left_x in range(self.width - 2):
                open_square = True
                for dy in range(3):
                    for dx in range(2):
                        if self.grid[top_y + dy][left_x + dx] & EAST:
                            open_square = False
                            break
                    if not open_square:
                        break
                if not open_square:
                    continue

                for dy in range(2):
                    for dx in range(3):
                        if self.grid[top_y + dy][left_x + dx] & SOUTH:
                            open_square = False
                            break
                    if not open_square:
                        break
                if open_square:
                    return True
        return False

    def _braid_maze(self) -> None:
        """Open dead-ends to create loops while preventing 3x3 open areas."""
        dead_ends: list[tuple[int, int]] = []

        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.blocked:
                    continue
                closed_walls = sum(
                    1
                    for _, _, _, wall, _ in DIRECTIONS
                    if self.grid[y][x] & wall
                )
                if closed_walls == 3:
                    dead_ends.append((x, y))

        self.rand_gen.shuffle(dead_ends)
        for cx, cy in dead_ends:
            closed_walls = sum(
                1
                for _, _, _, wall, _ in DIRECTIONS
                if self.grid[cy][cx] & wall
            )
            if closed_walls < 3:
                continue

            candidates: list[tuple[int, int, int, int]] = []
            for _, dx, dy, wall, opp in DIRECTIONS:
                if not (self.grid[cy][cx] & wall):
                    continue
                nx, ny = cx + dx, cy + dy
                if self.in_bounds(nx, ny) and (nx, ny) not in self.blocked:
                    candidates.append((nx, ny, wall, opp))

            self.rand_gen.shuffle(candidates)
            for nx, ny, wall, opp in candidates:
                self.grid[cy][cx] &= ~wall
                self.grid[ny][nx] &= ~opp
                if self._has_open_3x3():
                    self.grid[cy][cx] |= wall
                    self.grid[ny][nx] |= opp
                else:
                    break

    def _solve_bfs(self) -> tuple[str, list[tuple[int, int]]]:
        """Compute the shortest path from entry to exit using BFS."""
        queue: deque[tuple[int, int]] = deque([self.entry])
        parent: dict[
            tuple[int, int], tuple[tuple[int, int] | None, str]
        ] = {self.entry: (None, "")}

        while queue:
            cx, cy = queue.popleft()
            if (cx, cy) == self.exit_pos:
                break

            for label, dx, dy, wall, _ in DIRECTIONS:
                if self.grid[cy][cx] & wall:
                    continue

                nx, ny = cx + dx, cy + dy
                if not self.in_bounds(nx, ny) or (nx, ny) in parent:
                    continue

                parent[(nx, ny)] = ((cx, cy), label)
                queue.append((nx, ny))

        if self.exit_pos not in parent:
            raise ValueError("No valid path exists between entry and exit")

        letters: list[str] = []
        coords: list[tuple[int, int]] = []
        curr: tuple[int, int] | None = self.exit_pos

        while curr is not None:
            coords.append(curr)
            prev, move = parent[curr]
            if move:
                letters.append(move)
            curr = prev

        letters.reverse()
        coords.reverse()
        return "".join(letters), coords
