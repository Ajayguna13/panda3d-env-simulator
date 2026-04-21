# Panda3D 3D Environment Simulator

A fully navigable 3D maze environment built with **Panda3D + Python**, designed
as an AI agent training platform.

---

## Features

| Feature | Details |
|---|---|
| Procedural maze | Recursive back-tracker, configurable size & seed |
| Scene graph management | Layered node hierarchy; `flattenStrong()` wall batching |
| Lighting | Ambient + directional sun + goal-area point light |
| Camera modes | Follow · Free (WASD+mouse) · Top-down (cycle with **C**) |
| Collision detection | `CollisionTraverser` + `CollisionHandlerPusher`; wall boxes |
| AI agents | RandomAgent · BFSAgent · QLearningAgent (tabular) |
| HUD | Episode · Steps · Reward · Position · Camera mode |
| Rendering | Delta-time clamped task loop; `sync-video 0`; 4× MSAA |

---

## Setup

```bash
# 1. Install dependency
pip install panda3d

# 2. Run
python main.py
```

---

## Controls

| Key | Action |
|---|---|
| `WASD` | Move player |
| `C` | Cycle camera mode (Follow → Free → Top-Down) |
| `A` | Toggle AI agent on / off |
| `R` | Reset current episode |
| `F1` | Toggle HUD |
| `ESC` | Quit |

---

## CLI Options

```
python main.py --size 21          # 21×21 maze (must be odd)
python main.py --agent random     # random-walk AI
python main.py --agent qlearn     # Q-learning agent (trains across episodes)
python main.py --seed 42          # reproducible maze layout
```

---

## Project Structure

```
panda3d/
├── main.py               # ShowBase entry point; task loop; input
├── maze_builder.py       # Recursive back-tracker maze generation
├── scene_manager.py      # Scene graph; box geometry; fog
├── lighting_manager.py   # Ambient / directional / point lights
├── camera_controller.py  # Three camera modes
├── collision_manager.py  # CollisionTraverser + CollisionHandlerPusher
├── agent.py              # Player/AI agent node + collision sphere
├── ai_agent.py           # RandomAgent, BFSAgent, QLearningAgent
├── hud.py                # OnscreenText HUD overlay
├── config.prc            # Panda3D engine config
└── requirements.txt
```

---

## AI Agents

| Agent | Strategy | Notes |
|---|---|---|
| `random` | Random valid neighbour | Explores indefinitely |
| `bfs` | Breadth-first search | Guaranteed shortest path |
| `qlearn` | Tabular ε-greedy Q-learning | Improves across episodes; ε decays |
