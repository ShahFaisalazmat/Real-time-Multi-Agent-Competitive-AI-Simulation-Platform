# Real-Time Multi-Agent Competitive AI Simulation Platform 🐍🤖

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Pygame](https://img.shields.io/badge/UI-Pygame-darkgreen.svg)](https://www.pygame.org/)
[![VertexAI](https://img.shields.io/badge/LLM-Gemini%202.0%20Flash-blueviolet.svg)](https://cloud.google.com/vertex-ai)
[![Architecture](https://img.shields.io/badge/Architecture-Cooperative%20Multi--Agent-orange.svg)]()

An advanced, feature-rich **Competitive Multi-Agent Sandbox and Game** built using Pygame. The platform pits players against cooperative AI agents in real-time, operating under dynamic balance controllers, explainability monitors, and large language model (LLM) cognitive strategies.

This is not a standard retro Snake game. It is a highly engineered **AI simulation playground** demonstrating multi-agent orchestration, heuristic and search algorithms (A*, BFS flood fill, Minimax), explainable AI (XAI), and active LLM integration (Google Vertex AI + Gemini 2.0).

---

## 🏗️ Multi-Agent Architecture Overview

The platform uses a sophisticated hierarchical agent structure where a **Master Strategy Agent** coordinates specialized sub-agents to make split-second survival and combat choices, while external orchestrators balance gameplay in real-time.

```mermaid
graph TD
    %% Main Loop
    ML[Game Loop / Tick] -->|Telemetry| DC[Difficulty Controller Agent]
    ML -->|Tick Signals| SO[Strategy Agent: Master Orchestrator]
    
    %% Difficulty Director
    DC -->|Dynamic FPS & Aggression| ML
    
    %% Master Orchestrator inputs
    SO -->|Orchestrate| PA[Pathfinder Agent]
    SO -->|Orchestrate| TA[Threat Analysis Agent]
    SO -->|Orchestrate| SA[Survival Agent]
    SO -->|Orchestrate| CA[Combat Agent]
    
    %% Sub-agent algorithms
    PA -->|A* Search + BFS| SA_Res[Safest Path to Food]
    TA -->|Proximity Heuristics| TA_Res[Hazard & Squeeze Threat]
    SA -->|BFS Flood Fill| SF_Res[Open Space Counting]
    CA -->|Minimax + Alpha-Beta| CA_Res[Interception & Block Targets]
    
    %% Integration to decision
    SA_Res & TA_Res & SF_Res & CA_Res -->|State Evaluations| SO
    SO -->|Formulate Strategy| ES[Explainability Agent]
    SO -->|Decide Direction| ML
    
    %% LLM Agents
    ML -->|Player Moves| RA[Rival Agent: LLM Gemini]
    RA -->|Tactic & Target Zone| CA
    
    %% Styling
    style SO fill:#4895ef,stroke:#333,stroke-width:2px,color:#fff
    style DC fill:#63cab7,stroke:#333,stroke-width:2px,color:#fff
    style ES fill:#ef5350,stroke:#333,stroke-width:2px,color:#fff
    style RA fill:#9c27b0,stroke:#333,stroke-width:2px,color:#fff
```

### 🧠 The 6 Core Cooperative Agents

Every AI Snake is driven by a **Strategy Agent** that acts as the mind. It doesn't rely on simple heuristics; instead, it coordinates several dedicated agent systems:

1. **Strategy Agent (Master Orchestrator):** Gathers assessments from Pathfinder, Threat, Survival, and Combat sub-agents. It computes a weighted target function to switch between **AGGRESSIVE_COMBAT** (chasing targets, cutting off opponents) and **DEFENSIVE_SURVIVAL** (escaping traps, seeking open space).
2. **Pathfinder Agent (A\* Search):** Calculates the absolute shortest, safest path to normal and golden food using an $f(n) = g(n) + h(n)$ cost model. Incorporates **Dynamic Obstacle Prediction** to predict opponent paths and actively avoid zones where opponents are highly likely to move next.
3. **Threat Analysis Agent (Hazard Predictor):** Scans surrounding coordinates for immediate risks. Scores danger from `0.0` (completely safe) to `1.0` (lethal collision). It evaluates head-on opponent proximity, side intercept angles, and corridor "squeeze hazards" where walls or other snake bodies block escape.
4. **Survival Agent (Flood Filler):** Performs a high-speed Breadth-First Search (BFS) area scan from each candidate direction. It counts the exact number of reachable free grid cells and flags trapping dead-ends if the reachable area is less than the snake's body length.
5. **Combat Intelligence Agent (Tactician):** Utilizes **Minimax Search with Alpha-Beta Pruning** (depth 3) to predict opponent movements, plan precise blocks, and score target interceptions. It identifies trapping angles and recommends special attacks (e.g. *Trap/Corner Block*, *Cutoff/Block*, *Intercept Angle*).
6. **Explainability Agent (XAI Live Commentary):** Telemeters the internal state, confidence percentages, and thoughts of all active sub-agents. It displays real-time, player-friendly strategic logs showing **why** the AI made a decision (e.g., *"I'm feeling cornered, so I chose LEFT to find safety and avoid crashing!"*).

---

## 🌟 Advanced Gameplay Features

* 🚀 **Adaptive Game Director Agent:** Acts as an AI director (incorporating Game Flow theory). It monitors player score, death rates, survival duration, and grid congestion. It dynamically triggers **Recovery Mode** (decreases game speed, reduces AI aggression) to avoid player frustration, or **Challenge Mode** (increases speed, maximizes AI intercept behaviors) to maintain excitement.
* 🤖 **LLM Cognitive Integration (Gemini 2.0):**
  * `RivalAgent`: Evaluates player history to identify movement patterns and instructs AI snakes with customized counter-tactics (*intercept_food*, *block_path*, *force_corner*).
  * `DifficultyAgent`: Performs high-level telemetry checks to adjust global simulation speed and active AI behaviors.
* 🏆 **Dynamic High-Score Manager:** Saves top records in a persistent JSON database with distinct leaderboards for Human vs. AI (`pvai`) and AI Arena Battle (`aibattle`).
* 🗺️ **Sleek Level Layouts:** Select between distinct arenas:
  * **Classic:** Unbounded open grid for high-speed combat.
  * **Maze:** A complex grid of horizontal and vertical corridors requiring tight navigation.
  * **Cross:** Divided by a large center wall shape creating four choke points.
  * **Spiral (Swirl):** A winding, non-trapping S-shape swirl corridor that restricts general pathfinding.
* ✨ **Rich Visuals & Sound:** Screen shake on deaths, vibrant particle explosions on eating, flashing overlays during level-ups, smooth custom Segoe UI dashboard rendering, and robust mixer sound effects.

---

## 📁 Repository Directory Structure

```text
├── agents/
│   ├── combat_agent.py               # Minimax + Alpha-Beta opponent predictor
│   ├── difficulty_agent.py           # LLM-based adaptive difficulty logic (VertexAI)
│   ├── difficulty_controller_agent.py# Adaptive Game Director (Flow theory heuristics)
│   ├── explainability_agent.py       # XAI translation and commentary parser
│   ├── pathfinder_agent.py           # A* pathfinding + Dynamic obstacle prediction
│   ├── rival_agent.py                # LLM-based rival tactic planner (VertexAI)
│   ├── strategy_agent.py             # Strategy Agent (Master Orchestrator)
│   ├── survival_agent.py             # BFS flood fill area evaluator
│   └── threat_analysis_agent.py      # Hazard, wall, and corridor squeeze evaluator
├── assets/
│   ├── sounds/                       # Eat, death, level-up sound fx
│   └── music/                        # Optional background tracks
├── scenes/                           # Screen states and configuration menus
│   ├── menu.py, mode_select.py, ai_select.py, map_select.py, name_input.py...
├── constants.py                      # Colors, grids, FPS, and presets
├── difficulty.py                     # Static game difficulty thresholds
├── game.py                           # Core game logic, food spawning, and collision rules
├── high_scores.json                  # JSON-backed leaderboard database
├── main.py                           # Pygame initialization & main execution loop
├── maps.py                           # Layout definitions and wall generators
├── player.py                         # Event handler for keyboard inputs
├── snake.py                          # Snake body growth and orientation state
├── sound_manager.py                  # Procedural synthesizer & music engine
└── ui.py                             # SEG-UI dashboards and particle effects renderer
```

---

## 🛠️ Installation & Setup

### Prerequisites

Ensure you have **Python 3.8 or higher** installed.

### 1. Install Dependencies

Install Pygame and Google Vertex AI dependencies:

```bash
pip install pygame google-cloud-aiplatform
```

> [!NOTE]
> If you plan on enabling the LLM Cognitive Agents (`rival_agent.py` and `difficulty_agent.py`), you must set up your Google Cloud/Vertex AI credentials on your system or run an authenticated terminal.
>
> If credentials are not present, the game gracefully falls back to highly robust offline heuristic balancing models automatically!

---

## 🎮 How to Run the Simulation

To start the platform, run `main.py`:

```bash
python main.py
```

### 🖥️ Game Configuration Flow

1. **Mode Selection:** Select **Player vs AI** (compete directly) or **AI Battle** (sandbox simulation watching A* vs Greedy vs Minimax).
2. **Setup:** Input your player tag (used for leaderboards).
3. **Difficulty:** Choose a baseline preset (*Easy*, *Medium*, *Hard*) or rely on the *Adaptive Director*.
4. **Speed Calibration:** Tune base tick rate (FPS) using a convenient drag-and-drop UI slider.
5. **Map Choice:** Select from Classic, Maze, Cross, or Spiral layouts.
6. **Agent Selection:** Select which cooperative AI bots you want to play against.

---

## 🎮 Game Controls & UI HUD Guide

### Keyboard Controls

* **Movement:** Use Arrow Keys ($\uparrow \downarrow \leftarrow \rightarrow$) or **W, A, S, D** to control your blue player snake.
* **Pause:** Press **P** to temporarily halt the simulation.
* **Quit:** Press **Escape** or click the window close button to exit back to the menu.

### Visual HUD Dashboards

The right panel displays a premium, real-time telemetry control station:

* **Scores:** Shows active lengths and elimination states for all snakes.
* **Cooperative Agent Dashboard:** Inside each active AI's panel card, you get live telemetry:
  * **Strategy State:** Toggles dynamically between `AGGRESSIVE` ⚔️ and `DEFENSIVE` 🛡️.
  * **Confidence score:** Calculated based on safe cells vs hazard paths.
  * **Pathfinder status:** Highlights whether it has successfully secured a target path or is forced into escape routes.
  * **Threat Meter:** Displays live warning states: `LOW` 🟢, `MEDIUM` 🟡, or `HIGH` 🔴.
  * **Space Reachable:** Tracks active safe cells count using flood fill.
* **Difficulty Controller Agent Panel:** Shows live director commentary detailing why parameters (such as speed and AI aggression) are being altered, along with predicted player engagement scores.

---

## 🔬 Core Algorithms Explained

### 1. Shortest Path Navigation (Pathfinder A\*)
The Pathfinder agent searches for a path using:
$$f(n) = g(n) + h(n)$$
where $g(n)$ is the path cost from the start node to $n$, and $h(n)$ is the Manhattan distance heuristic to the food coordinate:
$$h(n) = |x_n - x_{food}| + |y_n - y_{food}|$$
It maintains a priority queue of open coordinates to guarantee the shortest distance while treating walls and opponent segments as hard blocks.

### 2. Trapping Avoidance (Survival BFS Area Count)
To ensure the snake doesn't enter a terminal dead end, the Survival agent runs a flood-fill algorithm. Starting at the target node, it adds neighbors to a Queue:
$$\text{Reachable Area} = |\{\text{Visited Nodes via BFS Search}\}|$$
If this value drops below $1.5 \times \text{snake length}$, the Strategy Agent overrides the pathfinder and makes an emergency escape maneuver.

### 3. Opponent Interception Prediction (Minimax with $\alpha-\beta$ Pruning)
The Combat agent constructs a game tree representing potential turns. It maximizes the scoring function for itself and minimizes it for the opponent:
$$\max(f) \quad \text{vs} \quad \min(g)$$
Using alpha-beta boundaries, it prunes branches that are mathematically guaranteed to yield sub-optimal moves, maintaining high FPS execution:
$$\alpha \ge \beta \implies \text{Prune branch}$$

---

## ⚖️ License & Acknowledgements

* **Development Platform:** Developed using Pygame for rendering, sound, and event dispatching.
* **AI Cognitive Models:** Integrates Google Vertex AI Generative SDK for LLM strategic routing.

Developed as a highly structured simulation playground to study cooperative agents, heuristic search, game state explainability, and real-time behavioral adaptation. 🚀
