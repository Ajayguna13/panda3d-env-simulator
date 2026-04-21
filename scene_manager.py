"""
scene_manager.py
Wraps the Panda3D scene graph.  Builds maze geometry (floor, walls, ceiling,
goal marker) from a MazeData instance and manages node lifecycle.
"""

from panda3d.core import (
    NodePath, GeomNode, Geom, GeomTriangles,
    GeomVertexFormat, GeomVertexData, GeomVertexWriter,
    CardMaker, Vec4, AmbientLight, Fog,
)
from maze_builder import MazeData

# ── Palette ────────────────────────────────────────────────────────────────
WALL_COLOR  = Vec4(0.28, 0.30, 0.40, 1)
FLOOR_COLOR = Vec4(0.18, 0.16, 0.14, 1)
CEIL_COLOR  = Vec4(0.12, 0.12, 0.18, 1)
GOAL_COLOR  = Vec4(0.10, 0.95, 0.40, 1)


# ── Low-level geometry helper ──────────────────────────────────────────────

def _make_box_node(w: float, h: float, d: float) -> GeomNode:
    """Return a GeomNode for a solid axis-aligned box (x=w, y=h, z=d).
    Origin is at the (0,0,0) corner — i.e. box occupies 0→w, 0→h, 0→d."""
    fmt    = GeomVertexFormat.getV3n3()
    vdata  = GeomVertexData("box", fmt, Geom.UHStatic)
    vertex = GeomVertexWriter(vdata, "vertex")
    normal = GeomVertexWriter(vdata, "normal")

    faces = [
        # normal_xyz               quad vertices (x,y,z)
        ((0,  0,  1), [(0,0,d),(w,0,d),(w,h,d),(0,h,d)]),   # top
        ((0,  0, -1), [(0,h,0),(w,h,0),(w,0,0),(0,0,0)]),   # bottom
        ((0, -1,  0), [(0,0,0),(w,0,0),(w,0,d),(0,0,d)]),   # front
        ((0,  1,  0), [(w,h,0),(0,h,0),(0,h,d),(w,h,d)]),   # back
        ((-1, 0,  0), [(0,h,0),(0,0,0),(0,0,d),(0,h,d)]),   # left
        ((1,  0,  0), [(w,0,0),(w,h,0),(w,h,d),(w,0,d)]),   # right
    ]

    tris = GeomTriangles(Geom.UHStatic)
    vi   = 0
    for norm, verts in faces:
        for x, y, z in verts:
            vertex.addData3(x, y, z)
            normal.addData3(*norm)
        tris.addVertices(vi,     vi + 1, vi + 2)
        tris.addVertices(vi,     vi + 2, vi + 3)
        vi += 4

    geom = Geom(vdata)
    geom.addPrimitive(tris)
    node = GeomNode("box")
    node.addGeom(geom)
    return node


# ── SceneManager ───────────────────────────────────────────────────────────

class SceneManager:

    def __init__(self, base):
        self.base      = base
        self.root      = base.render.attachNewNode("scene_root")
        self.wall_root = None
        self.goal_np   = None

    # ── Public API ─────────────────────────────────────────────────────────

    def build_from_maze(self, maze: MazeData):
        self._build_floor_ceiling(maze)
        self._build_walls(maze)
        self._build_goal(maze)
        self._add_fog()

    def clear(self):
        self.root.removeNode()
        self.root = self.base.render.attachNewNode("scene_root")

    # ── Private builders ───────────────────────────────────────────────────

    def _build_floor_ceiling(self, maze: MazeData):
        total = maze.cols * maze.cell_size

        # Floor
        cm = CardMaker("floor")
        cm.setFrame(0, total, 0, total)
        floor = self.root.attachNewNode(cm.generate())
        floor.setP(-90)
        floor.setPos(0, 0, 0)
        floor.setColor(FLOOR_COLOR)

        # Ceiling
        cm2 = CardMaker("ceiling")
        cm2.setFrame(0, total, 0, total)
        ceil = self.root.attachNewNode(cm2.generate())
        ceil.setP(90)
        ceil.setPos(0, total, maze.wall_height)
        ceil.setColor(CEIL_COLOR)

    def _build_walls(self, maze: MazeData):
        cs = maze.cell_size
        wh = maze.wall_height
        walls = self.root.attachNewNode("walls")

        box_node = _make_box_node(cs, cs, wh)

        for r in range(maze.rows):
            for c in range(maze.cols):
                if maze.grid[r][c] == 1:
                    np = walls.attachNewNode(box_node)
                    np.setPos(c * cs, r * cs, 0)
                    np.setColor(WALL_COLOR)

        # Merge draw calls for performance
        walls.flattenStrong()
        self.wall_root = walls

    def _build_goal(self, maze: MazeData):
        gx, gy = maze.goal_world
        cs     = maze.cell_size

        # Glowing floor tile
        cm = CardMaker("goal_tile")
        cm.setFrame(-cs * 0.45, cs * 0.45, -cs * 0.45, cs * 0.45)
        goal = self.root.attachNewNode(cm.generate())
        goal.setP(-90)
        goal.setPos(gx, gy, 0.02)
        goal.setColor(GOAL_COLOR)
        goal.setLightOff()          # always bright regardless of lighting

        self.goal_np = goal

    def _add_fog(self):
        fog = Fog("distance_fog")
        fog.setColor(0.05, 0.05, 0.08)
        fog.setExpDensity(0.04)
        self.base.render.setFog(fog)
