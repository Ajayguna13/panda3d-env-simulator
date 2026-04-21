"""
collision_manager.py
Wires Panda3D's CollisionTraverser + CollisionHandlerPusher so that the agent
is physically blocked by maze walls.  Also exposes a CollisionHandlerQueue for
discrete goal-detection events (handled in main.py by position check instead,
so the Pusher alone suffices here).
"""

from panda3d.core import (
    CollisionTraverser, CollisionHandlerPusher,
    CollisionNode, CollisionBox,
    BitMask32, Point3,
)
from maze_builder import MazeData


# Collision bitmasks
MASK_WALL  = BitMask32.bit(0)
MASK_AGENT = BitMask32.bit(1)


class CollisionManager:

    def __init__(self, base):
        self.base      = base
        self.traverser = CollisionTraverser("col_traverser")
        self.pusher    = CollisionHandlerPusher()
        self.pusher.setHorizontal(True)   # prevent vertical sliding on walls

        # Show collision geometry in debug mode (toggle with --debug flag)
        # self.traverser.showCollisions(base.render)

    # ── Public ──────────────────────────────────────────────────────────────

    def build_wall_colliders(self, maze: MazeData):
        """Create CollisionBox nodes for every wall cell."""
        cs  = maze.cell_size
        wh  = maze.wall_height
        half = cs * 0.5

        wall_root = self.base.render.attachNewNode("wall_colliders")

        for r in range(maze.rows):
            for c in range(maze.cols):
                if maze.grid[r][c] == 1:
                    cx = c * cs + half
                    cy = r * cs + half
                    cz = wh  * 0.5

                    cn = CollisionNode(f"wall_{r}_{c}")
                    cn.addSolid(CollisionBox(Point3(cx, cy, cz),
                                            half, half, wh * 0.5))
                    cn.setFromCollideMask(BitMask32.allOff())
                    cn.setIntoCollideMask(MASK_WALL)
                    wall_root.attachNewNode(cn)

    def register_agent(self, agent):
        """Attach the agent's collision sphere to the traverser+pusher."""
        self.pusher.addCollider(agent.col_np, agent.node)
        self.traverser.addCollider(agent.col_np, self.pusher)

    def update(self):
        self.traverser.traverse(self.base.render)
