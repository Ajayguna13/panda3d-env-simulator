"""
camera_controller.py
Three camera modes cycled with the C key:

  FREE      — WASD + mouse-look; full first-person exploration
  FOLLOW    — third-person chase cam locked behind the agent
  TOP_DOWN  — orthographic bird's-eye overview of the whole maze
"""

from enum import Enum, auto
from panda3d.core import Vec3, Point3


class CameraMode(Enum):
    FOLLOW   = auto()
    FREE     = auto()
    TOP_DOWN = auto()

    def label(self) -> str:
        return self.name.replace("_", " ")


class CameraController:

    FOLLOW_OFFSET = Vec3(0, -6, 4)
    TOP_HEIGHT    = 35.0
    FREE_SPEED    = 10.0
    MOUSE_SENS    = 0.18

    def __init__(self, base, agent):
        self.base   = base
        self.agent  = agent
        self.mode   = CameraMode.FOLLOW
        self._yaw   = 180.0
        self._pitch = -15.0

        base.disableMouse()

    # ── Public ──────────────────────────────────────────────────────────────

    def cycle_mode(self):
        modes = list(CameraMode)
        self.mode = modes[(modes.index(self.mode) + 1) % len(modes)]
        self._center_mouse()

    def update(self, dt: float):
        if   self.mode == CameraMode.FREE:     self._update_free(dt)
        elif self.mode == CameraMode.FOLLOW:   self._update_follow()
        elif self.mode == CameraMode.TOP_DOWN: self._update_top_down()

    # ── Mode implementations ─────────────────────────────────────────────

    def _update_free(self, dt: float):
        win = self.base.win
        if win and self.base.mouseWatcherNode.hasMouse():
            cx, cy = win.getXSize() // 2, win.getYSize() // 2
            ptr    = win.getPointer(0)
            self._yaw   -= (ptr.getX() - cx) * self.MOUSE_SENS
            self._pitch  = max(-88, min(88, self._pitch - (ptr.getY() - cy) * self.MOUSE_SENS))
            win.movePointer(0, cx, cy)

        cam = self.base.camera
        cam.setHpr(self._yaw, self._pitch, 0)

        speed = self.FREE_SPEED * dt
        fwd   = self.base.render.getRelativeVector(cam, Vec3(0, speed, 0))
        right = self.base.render.getRelativeVector(cam, Vec3(speed, 0, 0))
        pos   = cam.getPos()
        km    = self.base.key_map
        if km.get("forward"):  pos += fwd
        if km.get("backward"): pos -= fwd
        if km.get("left"):     pos -= right
        if km.get("right"):    pos += right
        cam.setPos(pos)

    def _update_follow(self):
        ax, ay = self.agent.get_pos()
        target  = Point3(ax, ay, 1.0)
        cam_pos = target + self.FOLLOW_OFFSET
        self.base.camera.setPos(cam_pos)
        self.base.camera.lookAt(target)

    def _update_top_down(self):
        ax, ay = self.agent.get_pos()
        self.base.camera.setPos(ax, ay, self.TOP_HEIGHT)
        self.base.camera.setHpr(0, -90, 0)

    # ── Helpers ──────────────────────────────────────────────────────────

    def _center_mouse(self):
        win = self.base.win
        if win:
            win.movePointer(0, win.getXSize() // 2, win.getYSize() // 2)
