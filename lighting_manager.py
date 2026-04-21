"""
lighting_manager.py
Sets up the three-light rig used by the simulator:
  • AmbientLight  — soft fill to avoid pitch-black shadows
  • DirectionalLight — main "sun" casting directional shadows
  • PointLight(s)    — warm glow near the goal marker
"""

from panda3d.core import (
    AmbientLight, DirectionalLight, PointLight,
    Vec4, Vec3,
)
from maze_builder import MazeData


class LightingManager:

    def __init__(self, base):
        self.base   = base
        self._nodes = []   # keep references so we can remove later

    # ── Public ──────────────────────────────────────────────────────────────

    def setup(self, maze: MazeData = None):
        self._add_ambient()
        self._add_directional()
        if maze is not None:
            self._add_goal_point(maze)

    def teardown(self):
        for np in self._nodes:
            self.base.render.clearLight(np)
            np.removeNode()
        self._nodes.clear()

    # ── Private builders ────────────────────────────────────────────────────

    def _add_ambient(self):
        alight = AmbientLight("ambient")
        alight.setColor(Vec4(0.18, 0.18, 0.24, 1))
        alnp = self.base.render.attachNewNode(alight)
        self.base.render.setLight(alnp)
        self._nodes.append(alnp)

    def _add_directional(self):
        dlight = DirectionalLight("sun")
        dlight.setColor(Vec4(0.85, 0.80, 0.70, 1))
        dlnp  = self.base.render.attachNewNode(dlight)
        dlnp.setHpr(45, -60, 0)   # angle from upper-right
        self.base.render.setLight(dlnp)
        self._nodes.append(dlnp)

    def _add_goal_point(self, maze: MazeData):
        gx, gy = maze.goal_world
        plight  = PointLight("goal_light")
        plight.setColor(Vec4(0.1, 1.0, 0.4, 1))
        plight.setAttenuation(Vec3(0.5, 0.0, 0.08))   # constant, linear, quadratic
        plnp = self.base.render.attachNewNode(plight)
        plnp.setPos(gx, gy, 1.5)
        self.base.render.setLight(plnp)
        self._nodes.append(plnp)
