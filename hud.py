"""
hud.py
Heads-up display rendered with Panda3D OnscreenText nodes.
Shows: camera mode, episode, steps, reward, agent XY position, and controls.
"""

from direct.gui.OnscreenText import OnscreenText
from panda3d.core import TextNode


def _make_text(text, pos, scale=0.045, fg=(1,1,1,1), align=TextNode.ALeft):
    return OnscreenText(
        text=text,
        pos=pos,
        scale=scale,
        fg=fg,
        shadow=(0, 0, 0, 0.6),
        shadowOffset=(0.003, 0.003),
        align=align,
        mayChange=True,
        parent=None,   # aspect2d default
    )


class HUD:

    def __init__(self, base):
        self.base    = base
        self.visible = True

        # ── Top-left stats ───────────────────────────────────────────────
        self.lbl_episode = _make_text("", (-1.33,  0.94))
        self.lbl_steps   = _make_text("", (-1.33,  0.88))
        self.lbl_reward  = _make_text("", (-1.33,  0.82))
        self.lbl_pos     = _make_text("", (-1.33,  0.76))
        self.lbl_cam     = _make_text("", (-1.33,  0.70))

        # ── Bottom-left controls ─────────────────────────────────────────
        controls = (
            "[WASD] Move    [C] Camera    [Tab] Toggle AI\n"
            "[R] Reset      [F1] HUD      [ESC] Quit"
        )
        self.lbl_controls = _make_text(
            controls, (-1.33, -0.90),
            scale=0.038, fg=(0.75, 0.75, 0.75, 1)
        )

    # ── Public ──────────────────────────────────────────────────────────

    def toggle(self):
        self.visible = not self.visible
        for w in self._widgets():
            w.show() if self.visible else w.hide()

    def update(self, episode: int, steps: int, reward: float,
               agent, cam_mode):
        if not self.visible:
            return
        ax, ay = agent.get_pos()
        self.lbl_episode.setText(f"Episode : {episode}")
        self.lbl_steps  .setText(f"Steps   : {steps}")
        self.lbl_reward .setText(f"Reward  : {reward:+.1f}")
        self.lbl_pos    .setText(f"Pos     : ({ax:.1f}, {ay:.1f})")
        self.lbl_cam    .setText(f"Camera  : {cam_mode.label()}")

    def destroy(self):
        for w in self._widgets():
            w.destroy()

    # ── Private ──────────────────────────────────────────────────────────

    def _widgets(self):
        return [self.lbl_episode, self.lbl_steps, self.lbl_reward,
                self.lbl_pos, self.lbl_cam, self.lbl_controls]
