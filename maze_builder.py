"""
maze_builder.py
Procedural maze generation via recursive back-tracker algorithm.
Returns a MazeData dataclass consumed by SceneManager and the AI agents.
"""

import random
from dataclasses import dataclass, field
from typing import List, Tuple

CELL_SIZE   = 2.0   # world units per cell
WALL_HEIGHT = 2.5   # world units


@dataclass
class MazeData:
    grid:        List[List[int]]   # 0 = open, 1 = wall
    rows:        int
    cols:        int
    start:       Tuple[int, int]   # (row, col)
    goal:        Tuple[int, int]   # (row, col)
    cell_size:   float = CELL_SIZE
    wall_height: float = WALL_HEIGHT

    # ── World-space helpers ────────────────────────────────────────────────

    def cell_to_world(self, row: int, col: int) -> Tuple[float, float]:
        """Return the world (x, y) centre of a grid cell."""
        cs = self.cell_size
        return col * cs + cs * 0.5, row * cs + cs * 0.5

    @property
    def start_world(self) -> Tuple[float, float]:
        return self.cell_to_world(*self.start)

    @property
    def goal_world(self) -> Tuple[float, float]:
        return self.cell_to_world(*self.goal)

    def world_to_cell(self, wx: float, wy: float) -> Tuple[int, int]:
        cs = self.cell_size
        return int(wy / cs), int(wx / cs)

    def is_open(self, row: int, col: int) -> bool:
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col] == 0
        return False


class MazeBuilder:
    """Build a perfect maze of odd dimension *size* × *size*."""

    def __init__(self, size: int = 15, seed: int = None):
        # Enforce odd dimension so the border is always wall
        self.size = size if size % 2 == 1 else size + 1
        self.seed = seed

    def build(self) -> MazeData:
        rng = random.Random(self.seed)
        n   = self.size

        # Start with every cell a wall
        grid = [[1] * n for _ in range(n)]

        # ── Recursive back-tracker ─────────────────────────────────────────
        def carve(r: int, c: int):
            grid[r][c] = 0
            dirs = [(0, 2), (0, -2), (2, 0), (-2, 0)]
            rng.shuffle(dirs)
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 1:
                    grid[r + dr // 2][c + dc // 2] = 0   # knock out wall between
                    carve(nr, nc)

        carve(1, 1)

        # Ensure start / goal cells are open
        start = (1, 1)
        goal  = (n - 2, n - 2)
        grid[start[0]][start[1]] = 0
        grid[goal[0]][goal[1]]   = 0

        return MazeData(grid=grid, rows=n, cols=n, start=start, goal=goal)
