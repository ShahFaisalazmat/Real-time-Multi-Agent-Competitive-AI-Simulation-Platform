# agents/strategy_agent.py
import json
from constants import ALL_DIRS, OPPOSITE, GRID_COLS, GRID_ROWS
from agents.pathfinder_agent import PathfinderAgent
from agents.threat_analysis_agent import ThreatAnalysisAgent
from agents.survival_agent import SurvivalAgent
from agents.combat_agent import CombatAgent
from agents.explainability_agent import ExplainabilityAgent

class StrategyAgent:
    """
    Strategy Agent (Master Orchestrator):
    Role: Coordinates Pathfinder, Threat Analysis, Survival, and Combat Agents.
          Analyzes current state, decides strategy, selects final direction,
          and writes explaining execution logs.
    """
    def __init__(self, snake_id: int, name: str = "AI Snake"):
        self.snake_id = snake_id
        self.name = name
        
        # Sub-agents instantiation
        self.pathfinder = PathfinderAgent()
        self.threat_analyst = ThreatAnalysisAgent()
        self.survival_analyst = SurvivalAgent()
        self.combat_analyst = CombatAgent()
        self.explainability = ExplainabilityAgent()
        
        self.difficulty_level = 1
        self.last_decision = {}

    def set_difficulty(self, level: int):
        self.difficulty_level = level

    def get_direction(self, head: tuple, food: tuple, obstacles: set,
                      other_heads: list, current_dir: tuple, snake_length: int = 3) -> tuple:
        """
        Runs the Master Orchestration cycle to choose the optimal move.
        Returns a direction tuple (dx, dy).
        """
        # 1. Analyze environment
        threats = self.threat_analyst.evaluate_threats(head, obstacles, other_heads)
        reachable_spaces = self.survival_analyst.evaluate_all_moves(head, obstacles)
        combat_desirability = self.combat_analyst.evaluate_combat(head, food, obstacles, other_heads)
        combat_analysis = self.combat_analyst.analyze_combat(head, food, obstacles, other_heads, snake_length)
        
        # 2. Determine Pathfinder and Survival safety status
        path_analysis = self.pathfinder.analyze_path_and_survival(head, food, obstacles, snake_length, other_heads)
        path_to_food = path_analysis["selected_path"]
        pathfinder_status = "Optimal path found" if path_analysis["path_found"] else "No safe path to food"
        
        # Find next position on path
        path_next_pos = None
        if path_to_food and len(path_to_food) >= 2:
            path_next_pos = path_to_food[1]

        # 3. Dynamic Mode Selection (Strategy Agent reasoning)
        # Determine average/max threat and minimum survival space
        candidate_neighbors = []
        for dx, dy in ALL_DIRS:
            nx, ny = head[0] + dx, head[1] + dy
            if (dx, dy) != OPPOSITE.get(current_dir):
                candidate_neighbors.append((nx, ny))
                
        valid_survival_spaces = [reachable_spaces.get(n, 0) for n in candidate_neighbors]
        min_survival = min(valid_survival_spaces) if valid_survival_spaces else 0
        
        # Threat evaluation on immediate next candidates
        valid_threats = [threats.get(n, 1.0) for n in candidate_neighbors]
        avg_threat = sum(valid_threats)/len(valid_threats) if valid_threats else 1.0
        
        priority_reasoning = []
        # Append Pathfinder and Combat Agent detailed logs first to retain full step-by-step visibility
        priority_reasoning.extend(path_analysis["reasoning_logs"])
        priority_reasoning.extend(combat_analysis["combat_reasoning"])
        
        active_agents = ["Strategy Agent", "Pathfinder Agent", "Threat Analysis Agent", "Survival Agent"]
        
        # Switch strategy between Aggressive Combat vs Defensive Survival
        if path_analysis["survival_mode"] or min_survival < snake_length * 2 or avg_threat > 0.4:
            selected_strategy = "DEFENSIVE_SURVIVAL"
            priority_reasoning.append("High hazard risk, restricted space, or survival alert active. Prioritizing escape.")
            weights = {
                "pathfinder": 1.0,
                "threat": 12.0,      # High penalty
                "survival": 6.0,     # High priority for open spaces
                "combat": 0.5
            }
        else:
            selected_strategy = "AGGRESSIVE_COMBAT"
            active_agents.append("Combat Agent")
            priority_reasoning.append("Safe environment verified. Engaging aggressive food capture.")
            weights = {
                "pathfinder": 3.0,
                "threat": 5.0,
                "survival": 2.0,
                "combat": 4.0        # High priority for cutting off and intercepting
            }

        # 4. Score each valid candidate direction
        best_direction = current_dir
        best_score = -9999.0
        chosen_pos = None
        
        reverse_dir = OPPOSITE.get(current_dir)
        
        for dx, dy in ALL_DIRS:
            if (dx, dy) == reverse_dir:
                continue
                
            nx, ny = head[0] + dx, head[1] + dy
            pos = (nx, ny)
            
            # If definitely lethal, skip
            threat_val = threats.get(pos, 1.0)
            if threat_val >= 1.0:
                continue
                
            survival_val = reachable_spaces.get(pos, 0)
            combat_val = combat_desirability.get(pos, 0.0)
            
            # Pathfinder bonus
            path_val = 0.0
            if pos == path_next_pos:
                path_val = 10.0
                
            # Score formula: Path attraction + Survival reward + Combat reward - Threat penalty
            score = (path_val * weights["pathfinder"] + 
                     (survival_val / 10.0) * weights["survival"] + 
                     combat_val * weights["combat"] - 
                     threat_val * weights["threat"])
                     
            if score > best_score:
                best_score = score
                best_direction = (dx, dy)
                chosen_pos = pos

        # Fallback to prevent immediate collision if all scores are bad
        if chosen_pos is None:
            priority_reasoning.append("All options contain hazard. Performing emergency break-away.")
            for dx, dy in ALL_DIRS:
                if (dx, dy) != reverse_dir:
                    nx, ny = head[0] + dx, head[1] + dy
                    if 0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS and (nx, ny) not in obstacles:
                        best_direction = (dx, dy)
                        chosen_pos = (nx, ny)
                        break

        # 5. Log telemetry for Explainability Agent and UI dashboard
        chosen_pos = chosen_pos or head
        threat_index = threats.get(chosen_pos, 0.0)
        survival_cells = reachable_spaces.get(chosen_pos, 0)
        combat_target_dist = abs(chosen_pos[0] - food[0]) + abs(chosen_pos[1] - food[1])
        
        details = {
            "pathfinder_status": f"{pathfinder_status} ({path_analysis['danger_level']} danger)",
            "threat_index": threat_index,
            "survival_cells": max(survival_cells, path_analysis["reachable_area_score"]),
            "combat_target_dist": combat_target_dist
        }
        
        dir_names = { (0, -1): "UP", (0, 1): "DOWN", (-1, 0): "LEFT", (1, 0): "RIGHT" }
        final_action_str = dir_names.get(best_direction, "FORWARD")
        
        # Calculate decision confidence
        confidence = int(max(0, min(100, 100 - (threat_index * 100) + (10 if path_analysis["path_found"] else -20))))
        
        decision_log = self.explainability.log_tick(
            snake_id=self.snake_id,
            snake_name=self.name,
            active_agents=active_agents,
            priorities=priority_reasoning,
            selected_strategy=selected_strategy,
            final_action=final_action_str,
            confidence=confidence,
            details=details
        )
        
        self.last_decision = decision_log
        return best_direction

    def get_orchestrator_log(self) -> dict:
        """
        Returns latest JSON logging of reasoning step-by-step
        matching user's exact requested schema.
        """
        return self.last_decision or {
            "active_agents": ["Strategy Agent"],
            "priority_reasoning": ["Warming up"],
            "selected_strategy": "INITIALIZING",
            "final_action": "NONE",
            "confidence": 100,
            "execution_log": []
        }
        
if __name__ == "__main__":
    # Diagnostic self-test to verify all 6 agents load and coordinate
    print("Strategy Agent (Master Orchestrator) self-test starting...")
    orchestrator = StrategyAgent(snake_id=1, name="Test AI")
    dir = orchestrator.get_direction(
        head=(5, 5),
        food=(10, 5),
        obstacles=set([(5, 4)]),
        other_heads=[(15, 15)],
        current_dir=(1, 0),
        snake_length=3
    )
    print("Test Decision Success! Final selected direction:", dir)
    print("Explainability JSON Log:")
    print(json.dumps(orchestrator.get_orchestrator_log(), indent=2))
