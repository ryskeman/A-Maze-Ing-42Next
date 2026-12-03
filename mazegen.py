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
from collections import deque
import random
import sys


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

PATTERN_42: tuple[tuple[int, int], ...] = (
    (0, 0), (4, 0), (5, 0), (6, 0),
    (0, 1), (6, 1),
    (0, 2), (1, 2), (2, 2), (4, 2), (5, 2), (6, 2),
    (2, 3), (4, 3),
    (2, 4), (4, 4), (5, 4), (6, 4),
)


class MazeGenerator:
    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit_pos: tuple[int, int],
        perfect: bool = False,
        seed: int | None = None,
    ) -> None:
        """Initialize parameters and generate the maze."""
        if width <= 0 or height <= 0:
            raise ValueError("Error: Width and heigth must be greater than 0.")

        if not (0 <= entry[0] < width and 0 <= entry[1] < height):
            raise ValueError("Error: Entry coordinates must be in limits.")

        if not (0 <= exit_pos[0] < width and 0 <= exit_pos[1] < height):
            raise ValueError("Error: Exit coordinates must be in limits.")

        if entry == exit_pos:
            raise ValueError("Error: Entry and exit must be different.")

        self.width: int = width
        self.height: int = height
        self.entry: tuple[int, int] = entry
        self.exit_pos: tuple[int, int] = exit_pos
        self.perfect: bool = perfect
        self.seed: int | None = seed

        self.grid: list[list[int]] = []
        self.blocked: set[tuple[int, int]] = set()
        self.solution: str = ""
        self.solution_coords: list[tuple[int, int]] = []

        self.generate(seed=seed)

        # para que al instanciar gen = MazeGenerator(...)
        # el laberinto ya nazca generado y resuelto

    # 4. CREAR METODO GENERATE
    def generate(self, seed: int | None = None) -> None:
        """Generate (or regenerate) the maze and compute its shortest path."""
        # si seed no es none, actualiza seed a la seed que sea
        if seed is not None:
            self.seed = seed
        # crea generador local random
        rand_gen = random.Random(self.seed)
        # crea matriz llena de muros cerrados
        self.grid = [
            [ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)
        ]
        # resetea el bloqueo
        self.blocked = set()
        # llama a estampar patron 42
        if not self._stamp_42():
            print(
                "Error: Maze size or entry/exit position does not allow "
                "the '42' pattern.",
                file=sys.stderr,
            )

        # llama al arbol de excarvado
        self._carve_spanning_tree(rand_gen)
        # si no es PERFECT->
        if not self.perfect:
            self._braid_maze(rand_gen)
        # calcula y guarda la solucion
        self.solution, self.solution_coords = self._solve_bfs()

    # pattern_42:
    def _stamp_42(self) -> bool:
        # 1 Tamaño minimo 7x5 + margen
        if self.width < 9 or self.height < 7:
            return False
        # 2 centrado (width -7) (heigth-5) ambas /2
        start_x = (self.width - 7) // 2
        start_y = (self.height - 5) // 2
        # 3 coord absolutas cells = {}
        cells = {(start_x + dx, start_y + dy) for dx, dy in PATTERN_42}
        # 4 No pisar E ni X
        if self.entry in cells or self.exit_pos in cells:
            return False

        # 5 Regla extra para Perfect=false
        if not self.perfect:
            required_open = {
                (0, 0),
                (self.width - 1, 0),
                (0, self.height - 1),
                (self.width - 1, self.height - 1),
                (self.width // 2, self.height // 2),
            }
            if cells & required_open:
                return False
        # 6 guardar y confirmar
        self.blocked = cells
        return True

    # arbol de excarvado
    def _carve_spanning_tree(self, rand_gen: random.Random) -> None:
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
                nx, ny, wall, opp = rand_gen.choice(candidates)
                self.grid[cy][cx] &= ~wall
                self.grid[ny][nx] &= ~opp
                visited.add((nx, ny))
                stack.append((nx, ny))
            else:
                stack.pop()

    def _braid_maze(self, rand_gen: random.Random) -> None:
        pass

    def _solve_bfs(self) -> tuple[str, list[tuple[int, int]]]:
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
                if not (0 <= nx < self.width and 0 <= ny < self.height):
                    continue

                if (nx, ny) in parent:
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
