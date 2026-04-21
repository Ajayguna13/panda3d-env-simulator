"""
main.py
Entry point for the Panda3D 3D Environment Simulator.

Usage
-----
    python main.py                          # BFS agent, 15×15 maze
    python main.py --size 21               # larger maze
    python main.py --agent random          # random wanderer
    python main.py --agent qlearn          # Q-learning (trains across episodes)
    python main.py --seed 42               # reproducible maze

Controls
--------
    WASD        Move player
    C           Cycle camera (Follow → Free → Top-Down)
    A           Toggle AI agent on/off
    R           Reset episode
    F1          Toggle HUD
    ESC         Quit
"""

import sys
import argparse

# ── Load config before ShowBase ───────────────────────────────────────────
from panda3d.core import loadPrcFile, loadPrcFileData
import os

# Always apply settings inline (loadPrcFile needs Unix-style paths on Windows)
loadPrcFileData("", """
window-title Panda3D 3D Environment Simulator
win-size 1280 720
fullscreen 0
show-frame-rate-meter 1
frame-rate-meter-side-color 0.2 0.8 0.4 1
sync-video 0
multisamples 4
""")

from direct.showbase.ShowBase import ShowBase
from direct.task import Task

from maze_builder  import MazeBuilder
from scene_manager import SceneManager
from lighting_manager  import LightingManager
from camera_controller import CameraController, CameraMode
from collision_manager import CollisionManager
from agent    import Agent
from ai_agent import RandomAgent, BFSAgent, QLearningAgent
from hud      import HUD

POLICY_MAP = {
    "random": RandomAgent,
    "bfs":    BFSAgent,
    "qlearn": QLearningAgent,
}


class Simulator(ShowBase):

    def __init__(self, args):
        super().__init__()
        self.args = args

        # ── State ──────────────────────────────────────────────────────
        self.episode      = 0
        self.steps        = 0
        self.total_reward = 0.0
        self.ai_running   = False

        # ── Build maze ────────────────────────────────────────────────
        self.maze_data = MazeBuilder(args.size, seed=args.seed).build()

        # ── Scene ──────────────────────────────────────────────────────
        self.scene_mgr = SceneManager(self)
        self.scene_mgr.build_from_maze(self.maze_data)

        # ── Lighting ───────────────────────────────────────────────────
        self.light_mgr = LightingManager(self)
        self.light_mgr.setup(self.maze_data)

        # ── Collision ──────────────────────────────────────────────────
        self.col_mgr = CollisionManager(self)
        self.col_mgr.build_wall_colliders(self.maze_data)

        # ── Player agent ───────────────────────────────────────────────
        sx, sy = self.maze_data.start_world
        self.agent = Agent(self, (sx, sy))
        self.col_mgr.register_agent(self.agent)

        # ── AI policy ──────────────────────────────────────────────────
        PolicyClass  = POLICY_MAP.get(args.agent, BFSAgent)
        self.ai      = PolicyClass(self.maze_data)

        # ── Camera ─────────────────────────────────────────────────────
        self.cam_ctrl = CameraController(self, self.agent)

        # ── HUD ────────────────────────────────────────────────────────
        self.hud = HUD(self)

        # ── Input ──────────────────────────────────────────────────────
        self.key_map = {k: False for k in ("forward", "backward", "left", "right")}
        self._setup_input()

        # ── Tasks ──────────────────────────────────────────────────────
        self.taskMgr.add(self._update, "main_update")

        self._start_episode()

    # ── Input setup ───────────────────────────────────────────────────────

    def _setup_input(self):
        self.accept("escape", sys.exit)
        self.accept("c",   self.cam_ctrl.cycle_mode)
        self.accept("r",   self._start_episode)
        self.accept("tab", self._toggle_ai)   # Tab toggles AI (avoids WASD 'a' conflict)
        self.accept("f1",  self.hud.toggle)

        # WASD movement
        bindings = [("w", "forward"), ("s", "backward"),
                    ("a", "left"),    ("d", "right")]
        for key, action in bindings:
            self.accept(key,          self._set_key, [action, True])
            self.accept(f"{key}-up",  self._set_key, [action, False])

    def _set_key(self, action: str, value: bool):
        self.key_map[action] = value

    def _toggle_ai(self):
        self.ai_running = not self.ai_running
        if self.ai_running:
            self.ai.reset()

    # ── Episode lifecycle ─────────────────────────────────────────────────

    def _start_episode(self):
        self.episode      += 1
        self.steps         = 0
        self.total_reward  = 0.0
        self.ai_running    = False
        sx, sy = self.maze_data.start_world
        self.agent.reset((sx, sy))
        self.ai.reset()

    def _check_goal(self) -> bool:
        gx, gy = self.maze_data.goal_world
        ax, ay = self.agent.get_pos()
        return abs(ax - gx) < 0.7 and abs(ay - gy) < 0.7

    # ── Main update task ──────────────────────────────────────────────────

    def _update(self, task):
        dt = globalClock.getDt()
        dt = min(dt, 0.05)   # clamp large spikes (e.g. window resize)

        # Movement
        if self.ai_running:
            action = self.ai.step(self.agent, self.maze_data)
            if action:
                self.agent.apply_action(action, dt)
        else:
            self.agent.apply_keys(self.key_map, dt)

        # Collision
        self.col_mgr.update()

        # Camera
        self.cam_ctrl.update(dt)

        # Goal check
        if self._check_goal():
            self.total_reward += max(0.0, 100.0 - self.steps * 0.1)
            self._start_episode()

        # Step accounting
        self.steps        += 1
        self.total_reward -= 0.01   # small per-step cost

        # HUD
        self.hud.update(self.episode, self.steps, self.total_reward,
                        self.agent, self.cam_ctrl.mode)

        return Task.cont


# ── CLI ───────────────────────────────────────────────────────────────────

def parse_args():
    p = argparse.ArgumentParser(description="Panda3D 3D Environment Simulator")
    p.add_argument("--size",  type=int, default=15,
                   help="Maze side length (odd integer, default 15)")
    p.add_argument("--agent", default="bfs",
                   choices=list(POLICY_MAP),
                   help="AI policy to use when AI is toggled on")
    p.add_argument("--seed",  type=int, default=None,
                   help="Random seed for reproducible mazes")
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.size % 2 == 0:
        args.size += 1   # enforce odd
    sim = Simulator(args)
    sim.run()
