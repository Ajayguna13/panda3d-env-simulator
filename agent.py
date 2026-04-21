"""
agent.py
Represents the navigating agent (player or AI) inside the maze.
Handles the visual node, collision sphere, movement, and action API.
"""

from panda3d.core import (
    Vec4, Vec3,
    CollisionNode, CollisionSphere,
    BitMask32,
)
from collision_manager import MASK_AGENT, MASK_WALL

AGENT_HEIGHT = 0.55   # z centre offset above floor
AGENT_RADIUS = 0.32   # collision sphere radius
MOVE_SPEED   = 4.5    # world units per second (player-controlled)


class Agent:

    def __init__(self, base, start_pos: tuple, color: Vec4 = Vec4(0.2, 0.7, 1.0, 1)):
        self.base  = base
        self._color = color

        # ── Visual ──────────────────────────────────────────────────────────
        self.node = base.loader.loadModel("models/smiley")
        self.node.reparentTo(base.render)
        self.node.setScale(0.28)
        self.node.setColor(color)

        # ── Collision sphere ─────────────────────────────────────────────
        cn = CollisionNode("agent_col")
        cn.addSolid(CollisionSphere(0, 0, 0, AGENT_RADIUS))
        cn.setFromCollideMask(MASK_WALL)
        cn.setIntoCollideMask(BitMask32.allOff())
        self.col_np = self.node.attachNewNode(cn)

        self.reset(start_pos)

    # ── Lifecycle ────────────────────────────────────────────────────────

    def reset(self, pos: tuple):
        wx, wy = pos
        self.node.setPos(wx, wy, AGENT_HEIGHT)

    # ── Accessors ────────────────────────────────────────────────────────

    def get_pos(self) -> tuple:
        p = self.node.getPos()
        return p.x, p.y

    # ── Movement ─────────────────────────────────────────────────────────

    def move_to(self, wx: float, wy: float):
        """Teleport (grid-snapped, used by AI agents)."""
        self.node.setPos(wx, wy, AGENT_HEIGHT)

    def apply_action(self, action: tuple, dt: float):
        """Apply a (dx, dy) direction vector at AI speed."""
        dx, dy = action
        length = (dx * dx + dy * dy) ** 0.5
        if length > 0:
            dx /= length
            dy /= length
        p = self.node.getPos()
        self.node.setPos(p.x + dx * MOVE_SPEED * dt,
                         p.y + dy * MOVE_SPEED * dt,
                         AGENT_HEIGHT)

    def apply_keys(self, key_map: dict, dt: float):
        """Apply WASD input from the player."""
        dx = dy = 0.0
        if key_map.get("forward"):  dy += 1.0
        if key_map.get("backward"): dy -= 1.0
        if key_map.get("right"):    dx += 1.0
        if key_map.get("left"):     dx -= 1.0
        if dx or dy:
            self.apply_action((dx, dy), dt)

    # ── AI helper ────────────────────────────────────────────────────────

    def get_valid_actions(self, maze_grid: list, cell_size: float) -> list:
        """Return (dx, dy) world-direction tuples for passable neighbours."""
        wx, wy = self.get_pos()
        row = int(wy / cell_size)
        col = int(wx / cell_size)
        actions = []
        for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nr, nc = row + dr, col + dc
            if (0 <= nr < len(maze_grid) and
                    0 <= nc < len(maze_grid[0]) and
                    maze_grid[nr][nc] == 0):
                actions.append((float(dc), float(dr)))
        return actions
