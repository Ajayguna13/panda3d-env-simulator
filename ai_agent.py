"""
ai_agent.py
Three pluggable AI policies for the maze simulator:

  RandomAgent   — picks a random valid action each step
  BFSAgent      — computes a guaranteed shortest-path via BFS, follows it
  QLearningAgent — tabular Q-learning stub; trains across episodes

All agents share the same interface:
    agent.reset()
    action = agent.step(player_agent, maze_data)   → (dx, dy) or None
"""

import random
import collections
from typing import Optional, Tuple
from maze_builder import MazeData

Action = Tuple[float, float]   # (dx, dy) world direction


# ── Helpers ────────────────────────────────────────────────────────────────

def _world_to_cell(wx: float, wy: float, cs: float) -> Tuple[int, int]:
    return int(wy / cs), int(wx / cs)

def _cell_to_world_centre(row: int, col: int, cs: float) -> Tuple[float, float]:
    return col * cs + cs * 0.5, row * cs + cs * 0.5

DIRS = [(0, 1), (0, -1), (1, 0), (-1, 0)]   # (dr, dc)


# ── Random Agent ───────────────────────────────────────────────────────────

class RandomAgent:
    """Wanders randomly; never revisits unless forced."""

    def __init__(self, maze: MazeData):
        self.maze = maze
        self._last_cell = None

    def reset(self):
        self._last_cell = None

    def step(self, player_agent, maze: MazeData) -> Optional[Action]:
        wx, wy = player_agent.get_pos()
        cs     = maze.cell_size
        row, col = _world_to_cell(wx, wy, cs)

        neighbours = []
        for dr, dc in DIRS:
            nr, nc = row + dr, col + dc
            if maze.is_open(nr, nc) and (nr, nc) != self._last_cell:
                neighbours.append((nr, nc, dc, dr))

        if not neighbours:
            # Backtrack: allow revisit
            for dr, dc in DIRS:
                nr, nc = row + dr, col + dc
                if maze.is_open(nr, nc):
                    neighbours.append((nr, nc, dc, dr))

        if not neighbours:
            return None

        nr, nc, dx, dy = random.choice(neighbours)
        self._last_cell = (row, col)
        tx, ty = _cell_to_world_centre(nr, nc, cs)
        return (tx - wx, ty - wy)   # vector toward next cell


# ── BFS Agent ─────────────────────────────────────────────────────────────

class BFSAgent:
    """Computes a shortest path to the goal at reset; follows it step by step."""

    def __init__(self, maze: MazeData):
        self.maze = maze
        self._path: list = []   # list of (row, col) cells to visit
        self._step_idx = 0

    def reset(self):
        self._path     = []
        self._step_idx = 0
        self._compute_path(self.maze)

    def _compute_path(self, maze: MazeData):
        start = maze.start
        goal  = maze.goal
        grid  = maze.grid

        queue   = collections.deque([start])
        visited = {start: None}

        while queue:
            cur = queue.popleft()
            if cur == goal:
                break
            r, c = cur
            for dr, dc in DIRS:
                nxt = (r + dr, c + dc)
                nr, nc = nxt
                if (nxt not in visited and
                        0 <= nr < maze.rows and
                        0 <= nc < maze.cols and
                        grid[nr][nc] == 0):
                    visited[nxt] = cur
                    queue.append(nxt)

        # Reconstruct
        path, node = [], goal
        while node is not None:
            path.append(node)
            node = visited.get(node)
        path.reverse()
        self._path = path

    def step(self, player_agent, maze: MazeData) -> Optional[Action]:
        if self._step_idx >= len(self._path):
            return None

        wx, wy = player_agent.get_pos()
        cs     = maze.cell_size
        cur_cell = _world_to_cell(wx, wy, cs)

        # Advance path pointer until we point to the NEXT unvisited cell
        while (self._step_idx < len(self._path) and
               self._path[self._step_idx] == cur_cell):
            self._step_idx += 1

        if self._step_idx >= len(self._path):
            return None

        tr, tc = self._path[self._step_idx]
        tx, ty = _cell_to_world_centre(tr, tc, cs)
        return (tx - wx, ty - wy)


# ── Q-Learning Agent (tabular stub) ───────────────────────────────────────

class QLearningAgent:
    """
    Tabular ε-greedy Q-learning agent.
    State  : (row, col) grid cell
    Actions: 4 cardinal directions
    Reward : -1 per step, +100 on goal
    """

    ALPHA   = 0.15    # learning rate
    GAMMA   = 0.95    # discount factor
    EPS_MAX = 1.0     # initial exploration
    EPS_MIN = 0.05
    EPS_DECAY = 0.995

    def __init__(self, maze: MazeData):
        self.maze    = maze
        self.q_table: dict = {}   # (state, action_idx) → float
        self.epsilon = self.EPS_MAX
        self._prev_state  = None
        self._prev_action = None
        self.episode = 0

    def reset(self):
        self._prev_state  = None
        self._prev_action = None
        self.episode     += 1
        # Decay exploration
        self.epsilon = max(self.EPS_MIN, self.epsilon * self.EPS_DECAY)

    def _q(self, state, action_idx: int) -> float:
        return self.q_table.get((state, action_idx), 0.0)

    def _best_action(self, state, valid_mask: list) -> int:
        best_idx, best_val = 0, float("-inf")
        for i, valid in enumerate(valid_mask):
            if valid:
                v = self._q(state, i)
                if v > best_val:
                    best_val, best_idx = v, i
        return best_idx

    def step(self, player_agent, maze: MazeData) -> Optional[Action]:
        wx, wy   = player_agent.get_pos()
        cs       = maze.cell_size
        row, col = _world_to_cell(wx, wy, cs)
        state    = (row, col)

        # Which cardinal moves are valid?
        valid_mask = []
        for dr, dc in DIRS:
            valid_mask.append(maze.is_open(row + dr, col + dc))

        if not any(valid_mask):
            return None

        # ε-greedy action selection
        if random.random() < self.epsilon:
            valid_indices = [i for i, v in enumerate(valid_mask) if v]
            action_idx    = random.choice(valid_indices)
        else:
            action_idx = self._best_action(state, valid_mask)

        # TD update for previous step
        if self._prev_state is not None:
            goal_r, goal_c = maze.goal
            reward = 100.0 if (row == goal_r and col == goal_c) else -1.0
            best_next = max(self._q(state, i) for i in range(4))
            old_q     = self._q(self._prev_state, self._prev_action)
            self.q_table[(self._prev_state, self._prev_action)] = (
                old_q + self.ALPHA * (reward + self.GAMMA * best_next - old_q)
            )

        self._prev_state  = state
        self._prev_action = action_idx

        # Translate action to world direction vector
        dr, dc = DIRS[action_idx]
        tr, tc = row + dr, col + dc
        if not maze.is_open(tr, tc):
            return None
        tx, ty = _cell_to_world_centre(tr, tc, cs)
        return (tx - wx, ty - wy)
