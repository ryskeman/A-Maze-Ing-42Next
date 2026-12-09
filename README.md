*This project has been created as part of the 42 curriculum by fernfern, jcortes.*

# A-Maze-Ing

## Description

**A-Maze-Ing** is a procedural 2D maze generator, solver, and interactive terminal visualizer written in Python 3.10+. Given a configuration file specifying dimensions, entry/exit coordinates, and generation rules, the program builds either a **perfect maze** (with a unique path between any two cells) or an **imperfect Pac-Man-style board** (with multiple loops and open corridors), embeds a centered `"42"` obstacle pattern when grid dimensions allow, exports the maze in hexadecimal wall-bitmask format alongside its shortest solution path, and renders an interactive ANSI-colored ASCII display in the terminal.

The core generation logic is decoupled into a standalone, pip-installable package (`mazegen`) so it can be reused directly in future projects.

---

## Instructions

### Requirements

- Python **3.10** or higher
- `pip` and `venv`

### Installation & Execution

Use the provided `Makefile` to set up the virtual environment, install dependencies (`pydantic`, `flake8`, `mypy`, `build`, `setuptools`), and run the application:

```bash
# Create .venv and install dependencies
make install

# Run the application using the default config.txt
make run

# Or run manually with a custom configuration file
.venv/bin/python3 a_maze_ing.py path/to/config.txt
```

### Additional Makefile Targets

```bash
make test         # Run the unit test suite
make debug        # Run the application under pdb
make lint         # Run flake8 and mypy checks
make lint-strict  # Run flake8 and mypy --strict
make build        # Build the reusable mazegen wheel and sdist into the root directory
make clean        # Remove Python caches and temporary build artifacts
make fclean       # Remove caches and the .venv virtual environment
```

### Interactive Terminal Controls

Once running, the terminal interface displays the rendered maze and provides four actions:

1. **Regenerate a new maze** — generates a fresh maze and overwrites `OUTPUT_FILE`.
2. **Show/Hide path from entry to exit** — toggles highlighting of the shortest path (`ON` / `OFF`).
3. **Rotate maze colors** — cycles through 5 high-contrast 256-color ANSI themes (`Classic`, `Matrix`, `Cyberpunk`, `Amber`, `Crimson`).
4. **Quit** — exits the program cleanly.

---

## Configuration File Format

The configuration file uses `KEY=VALUE` pairs (one per line). Blank lines and comments starting with `#` are ignored.

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
#ALGORITHM=prim
#SEED=42
```

| Key | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `WIDTH` | `int` (`> 0`) | Yes | Number of columns in the maze grid. |
| `HEIGHT` | `int` (`> 0`) | Yes | Number of rows in the maze grid. |
| `ENTRY` | `x,y` | Yes | Zero-based entry coordinates (`0 <= x < WIDTH`, `0 <= y < HEIGHT`). |
| `EXIT` | `x,y` | Yes | Zero-based exit coordinates (must differ from `ENTRY`). |
| `OUTPUT_FILE` | `str` | Yes | Destination file path for the hexadecimal maze and solution output. |
| `PERFECT` | `bool` | No | `True` for a single-solution perfect maze; `False` (default) for a multi-path Pac-Man-style maze. |
| `ALGORITHM` | `str` | No | Maze generation algorithm: `dfs` (Recursive Backtracker, default) or `prim` (Randomized Prim's). |
| `SEED` | `int` | No | Optional integer seed for deterministic, reproducible maze generation. |

---

## Maze Generation Algorithm

### Chosen Algorithm

The generator uses an iterative **Randomized Depth-First Search (Recursive Backtracker)** algorithm backed by a 4-bit wall bitmask per cell (`North = 1`, `East = 2`, `South = 4`, `West = 8`; closed cell = `15` / `F`):

1. **Obstacle Stamp (`"42"` Pattern):** Before carving passages, if `WIDTH >= 9` and `HEIGHT >= 7` and neither `ENTRY` nor `EXIT` overlaps the centered `7x5` bitmap (nor critical routing cells when `PERFECT=False`), those cells are marked as blocked (`0xF`). Otherwise, the pattern is omitted and a warning is printed to `stderr`.
2. **Spanning Tree Carving (`PERFECT=True`):** Starting from `ENTRY`, the generator performs a randomized depth-first walk using an explicit stack (avoiding Python's recursion limit on large grids), removing shared walls between adjacent unvisited cells until all reachable cells are connected in a single spanning tree.
3. **Multi-Path Loop Creation (`PERFECT=False`):** Dead ends are shuffled and selectively opened to create multiple independent loops while preserving full connectivity, keeping outer borders closed, and preventing open areas of `3x3` or larger.
4. **Shortest Path Solver:** A **Breadth-First Search (BFS)** computes the shortest valid path from `ENTRY` to `EXIT`, producing the cardinal direction sequence (`N`, `E`, `S`, `W`) written to `OUTPUT_FILE`.

### Why This Algorithm

- **Iterative safety:** Using an explicit stack instead of recursion prevents `RecursionError` on large mazes (`100x100+`).
- **Deterministic reproducibility:** Feeding a `random.Random(seed)` instance guarantees identical mazes for a given `SEED`.
- **Clean bitmask representation:** Storing walls as 4-bit integer bitmasks makes wall removal symmetric (`O(1)`), simplifies `"42"` obstacle masking, and maps directly to single-character hexadecimal serialization (`0`–`F`).

### Bonus Features

- **Multiple Generation Algorithms (`ALGORITHM`):** Supports both iterative **Randomized DFS** (`dfs`) and **Randomized Prim's Algorithm** (`prim`), selectable via `config.txt`.
- **Zero-Dead-End Pac-Man Boards (`PERFECT=False`):** Braids all dead ends outside the `"42"` pattern (`0` real dead ends verified by `maze_analyzer.py`), ensuring every corridor offers multiple escape routes without creating `3x3` open areas.
- **Real-Time Generation Animation:** Animates cell carving live in the terminal when the grid fits the current terminal dimensions, automatically switching to instant rendering on oversized grids to prevent terminal scroll corruption.

---

## Reusable Module (`mazegen`)

The standalone generator is packaged as `mazegen` (`mazegen-1.0.0-py3-none-any.whl` and `mazegen-1.0.0.tar.gz` at the repository root) using `pyproject.toml`.

### Installation in Another Project

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

### Rebuilding from Source

```bash
python3 -m venv .venv
.venv/bin/pip install build setuptools
.venv/bin/python3 -m build --outdir .
```

### Usage Example

```python
from mazegen import MazeGenerator

# Instantiate with custom dimensions, coordinates, mode, and seed
generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit_pos=(19, 14),
    perfect=True,
    seed=42,
)

# Access the generated structure (height x width matrix of 4-bit wall masks)
grid = generator.grid

# Access the shortest solution string (e.g., "EESSE...") and cell coordinates
solution_directions = generator.solution
solution_cells = generator.solution_coords

# Regenerate a new maze with a different seed
generator.generate(seed=100)
```

---

## Team and Project Management

### Roles

- **fernfern:** Configuration parser and Pydantic validation (`parser/`), hexadecimal file exporter (`maze/writer.py`), ANSI 256-color terminal renderer and interactive CLI (`maze/drawer.py`, `maze/session.py`, `a_maze_ing.py`), unit test suite (`tests/`), `Makefile`, and packaging setup (`pyproject.toml`).
- **jcortes:** Core maze generation and BFS solving algorithm (`mazegen.py`), `PERFECT=False` loop/dead-end logic, and standalone `mazegen` module packaging.

### Planning & Evolution

1. **Phase 1 — Architecture & Contracts:** Agreed on the 4-bit wall encoding (`N=1, E=2, S=4, W=8`), coordinate convention `(x, y)`, and the `MazeGenerator` interface so UI, parser, and generator could be developed in parallel.
2. **Phase 2 — Core Modules:** Built strict configuration parsing with `pydantic` and a prototype DFS generator to validate terminal rendering, color rotation, and hex output early.
3. **Phase 3 — Integration & Packaging:** Consolidated generation and BFS pathfinding into `mazegen.py`, verified `PERFECT=True` and `PERFECT=False` constraints, enforced `flake8` and `mypy --strict`, and packaged `mazegen` as a standalone wheel.

### What Worked Well & What Could Be Improved

- **What worked well:** Defining the bitmask representation and module boundaries up front allowed parallel development without merge conflicts, and strict static typing (`mypy --strict`) caught edge-case bugs early.
- **What could be improved:** Writing automated unit tests alongside the initial parser and generator modules from day one would have accelerated edge-case verification during integration.

---

## Resources & AI Usage

### Tools Used

- **Language & Environment:** Python 3.10+, `venv`, and `pip` for isolated dependency management.
- **Validation & Static Analysis:** `pydantic` for strict configuration schema validation, `flake8` for PEP 8 style compliance, and `mypy` (`--strict`) for static type checking.
- **Testing & Debugging:** Python's standard `unittest` framework for automated unit testing, `pdb` for interactive debugging, and the official `maze_analyzer.py` script for graph/wall verification.
- **Packaging & Version Control:** `build` and `setuptools` (`pyproject.toml`) to package the reusable `mazegen` wheel/sdist, and `Git` / `GitHub` for collaborative branching and code review.

### References

- [Maze Generation Algorithms — Jamis Buck (The Buckblog)](https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap)
- [Python Packaging User Guide (`pyproject.toml` & `build`)](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Pydantic v2 Documentation](https://docs.pydantic.dev/latest/)
- [ANSI Escape Codes — 256-Color Terminal Reference](https://en.wikipedia.org/wiki/ANSI_escape_code#8-bit)

### Use of AI

AI tools (LLM assistants) were used as a technical reference and peer-review aid during development for:
- Reviewing `pyproject.toml` and `setuptools` packaging configuration for PEP 621 / PEP 639 compliance.
- Brainstorming edge cases for configuration validation (`ConfigError`, `OSError`, out-of-bounds coordinates) and `"42"` pattern boundary checks.
- Drafting unit test scenarios and structuring documentation.

All code, algorithms, and architectural decisions were written, tested, and verified directly by the authors.