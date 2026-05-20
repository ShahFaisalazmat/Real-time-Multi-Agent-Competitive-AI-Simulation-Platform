# agents/difficulty_controller_agent.py
import random
from constants import DIFFICULTY_PRESETS, ADAPTIVE_THRESHOLDS, DIFF_LABELS, DIFF_COLORS, GRID_COLS, GRID_ROWS, PLAYER_ID

class DifficultyControllerAgent:
    """
    Adaptive Game Director Agent:
    Role: Monitors player performance, survival stats, AI dominance, and congestion.
          Performs dynamic balance adjustments (AI aggression, game speed, golden food spawns)
          to prevent player frustration and maintain tension and excitement.
    """
    def __init__(self, mode="pvai", explicit_difficulty="medium", adaptive=True, custom_fps=None):
        self.mode = mode
        self.adaptive = adaptive
        self.explicit_level = explicit_difficulty
        self._current_level = explicit_difficulty
        self.player_score = 0
        self.custom_fps = custom_fps
        self.aggression_level = 1  # 0: passive, 1: normal, 2: intercepting
        
        # Telemetry and director history
        self.survival_duration = 0.0
        self.recent_deaths = 0
        self.last_director_log = {}
        self.reasoning = "Balanced mode active. Monitoring player movement."

    def update(self, player_score, game=None):
        """
        Adapts difficulty dynamically by calling the direct_game orchestration loop.
        """
        # Increment survival duration based on game speed (dt)
        dt = 1.0 / self.get_fps()
        self.survival_duration += dt
        
        # Dynamic restart and death detection
        if player_score < self.player_score and player_score <= 1:
            self.recent_deaths += 1
            self.survival_duration = 0.0
            
        self.player_score = player_score
        
        # Estimate AI dominance and arena congestion if game object is available
        ai_dominance = 0.0
        arena_congestion = 0.0
        player_movement_quality = 85.0 # baseline score out of 100
        
        if game:
            alive_snakes = game.alive_snakes()
            # Calculate arena congestion
            occupied_cells = len(game.get_obstacles())
            total_cells = GRID_COLS * GRID_ROWS
            arena_congestion = (occupied_cells / total_cells) * 100.0
            
            # Calculate AI dominance
            ai_scores = [s.score for sid, s in alive_snakes.items() if sid != PLAYER_ID]
            if ai_scores and player_score > 0:
                ai_dominance = max(ai_scores) / player_score
            elif ai_scores:
                ai_dominance = max(ai_scores) / 1.0
                
            # Estimate player movement quality based on head proximity to obstacles
            player_snake = alive_snakes.get(PLAYER_ID)
            if player_snake:
                hx, hy = player_snake.head
                wall_neighbors = 0
                for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
                    nx, ny = hx + dx, hy + dy
                    if not (0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS) or (nx, ny) in game.get_obstacles(exclude_id=PLAYER_ID):
                        wall_neighbors += 1
                if wall_neighbors >= 2:
                    player_movement_quality = 50.0  # Tight spaces / high collision risk
                else:
                    player_movement_quality = 90.0  # Open clean spaces
                    
        # Invoke Adaptive Game Director Agent
        director_log = self.direct_game(
            player_score=self.player_score,
            survival_duration=self.survival_duration,
            recent_deaths=self.recent_deaths,
            ai_dominance=ai_dominance,
            arena_congestion=arena_congestion,
            player_movement_quality=player_movement_quality
        )
        
        self.last_director_log = director_log
        
        # Feed back reasoning into UI panel description
        if director_log["director_reasoning"]:
            self.reasoning = director_log["director_reasoning"][0]
            
        # Adapt baseline settings based on director's difficulty level
        diff = director_log["difficulty_level"]
        if "RECOVERY" in diff or diff == "EASY":
            self._current_level = "easy"
        elif "CHALLENGE" in diff or diff == "HARD":
            self._current_level = "hard"
        else:
            self._current_level = "medium"

    def direct_game(self, player_score: int, survival_duration: float, recent_deaths: int, 
                    ai_dominance: float, arena_congestion: float, player_movement_quality: float) -> dict:
        """
        Adaptive Game Director logic implementing flow theory and balancing rules.
        Returns the exact requested JSON schema.
        """
        balance_adjustments = []
        director_reasoning = []
        recommended_changes = []
        
        # Rule 1: Prevent gameplay frustration (Recovery Balancing)
        if recent_deaths >= 2 or (player_score < 3 and survival_duration < 15.0):
            difficulty_level = "RECOVERY_EASY"
            balance_adjustments.append("Trigger recovery balancing")
            balance_adjustments.append("Reduce AI aggression")
            balance_adjustments.append("Decrease game speed")
            
            director_reasoning.append(f"Player experiencing frustration (Deaths: {recent_deaths}, Score: {player_score}). Dialing down challenge.")
            director_reasoning.append("Activating recovery balancing. Slowing down grid updates to allow player reaction buffer.")
            
            recommended_changes.append("Decrease game speed target by 2 FPS.")
            recommended_changes.append("Calibrate AI snakes to passive/evasive behaviors.")
            self.aggression_level = 0
            
        # Rule 2: Keep gameplay exciting and addictive (Challenge Mode)
        elif player_score >= 12 and survival_duration > 45.0:
            difficulty_level = "CHALLENGE_EXPERT"
            balance_adjustments.append("Activate challenge mode")
            balance_adjustments.append("Increase AI aggression")
            balance_adjustments.append("Increase game speed")
            
            director_reasoning.append(f"Player is in flow channel (Score: {player_score}, Survival: {survival_duration:.1f}s). Elevating tension.")
            director_reasoning.append("Increasing game pacing to maintain excitement and avoid boredom.")
            
            recommended_changes.append("Increase game speed target by 3 FPS.")
            recommended_changes.append("Configure AI snakes to aggressive intercept/cutoff mode.")
            self.aggression_level = 2
            
        # Rule 3: Balance game state if AI dominates
        elif ai_dominance > 1.5:
            difficulty_level = "BALANCING_ASSIST"
            balance_adjustments.append("Spawn golden food")
            balance_adjustments.append("Reduce AI aggression")
            
            director_reasoning.append(f"AI dominance ratio is high ({ai_dominance:.1f}x). Spawning golden food to enable comeback.")
            director_reasoning.append("Reducing AI intercept efficiency to create escape opportunities for the player.")
            
            recommended_changes.append("Force golden food spawn queue override.")
            recommended_changes.append("Reduce AI head proximity penalty.")
            self.aggression_level = 1
            
        # Default: Adaptive flow matching
        else:
            difficulty_level = "ADAPTIVE_FLOW"
            balance_adjustments.append("Maintain baseline balance")
            
            director_reasoning.append(f"Player state stable (Score: {player_score}, Survival: {survival_duration:.1f}s). Optimizing matching coefficient.")
            
            recommended_changes.append("Game speed stabilized at baseline level.")
            recommended_changes.append("AI snakes on normal combat paths.")
            self.aggression_level = 1

        # Predict engagement score out of 100 using Flow Channel matching coefficient
        skill_factor = player_score + (survival_duration / 20.0)
        challenge_factor = 4 if difficulty_level == "RECOVERY_EASY" else (16 if difficulty_level == "CHALLENGE_EXPERT" else 8)
        flow_deviation = abs(skill_factor - challenge_factor)
        engagement_score = int(max(40, min(98, 95 - (flow_deviation * 1.5) - (recent_deaths * 4.0))))
        
        return {
            "difficulty_level": difficulty_level,
            "balance_adjustments": balance_adjustments,
            "engagement_score": engagement_score,
            "director_reasoning": director_reasoning,
            "recommended_changes": recommended_changes
        }

    def get_fps(self):
        """Return game speed (FPS) based on current difficulty, overridden by custom_fps if set."""
        if self.custom_fps is not None:
            return self.custom_fps
        level = self._current_level if self.adaptive else self.explicit_level
        # Director adjustment
        speed = DIFFICULTY_PRESETS[level]["base_speed"]
        if self.last_director_log.get("difficulty_level") == "RECOVERY_EASY":
            return max(5, speed - 2)
        elif self.last_director_log.get("difficulty_level") == "CHALLENGE_EXPERT":
            return min(25, speed + 3)
        return speed

    def get_label(self):
        if self.adaptive:
            director_diff = self.last_director_log.get("difficulty_level", "ADAPTIVE_FLOW")
            return f"DIRECTOR: {director_diff}"
        else:
            return DIFFICULTY_PRESETS[self.explicit_level]["name"]

    def get_color(self):
        level = self._current_level if self.adaptive else self.explicit_level
        idx = {"easy": 0, "medium": 1, "hard": 2}[level]
        return DIFF_COLORS[idx]

    def get_ai_difficulty(self):
        """Return AI difficulty level (0=easy, 1=medium, 2=hard)."""
        level = self._current_level if self.adaptive else self.explicit_level
        return DIFFICULTY_PRESETS[level]["ai_difficulty"]

    def get_ai_aggression(self):
        """Return aggression level (0, 1, 2) for AI snakes."""
        return self.aggression_level
        
    def get_reasoning(self) -> str:
        return self.reasoning

    def get_director_log(self) -> dict:
        """Returns the latest Game Director reasoning step-by-step."""
        return self.last_director_log or {
            "difficulty_level": "INITIALIZING",
            "balance_adjustments": ["Calibrating parameters"],
            "engagement_score": 90,
            "director_reasoning": ["Director monitoring system warming up."],
            "recommended_changes": ["None"]
        }

if __name__ == "__main__":
    import json
    print("Adaptive Game Director Agent self-test starting...")
    director = DifficultyControllerAgent(mode="pvai", explicit_difficulty="medium", adaptive=True)
    
    # Simulate a series of game states to verify rules and outputs
    
    # 1. Start state
    director.update(player_score=0)
    print("\n--- Initial State ---")
    print(json.dumps(director.get_director_log(), indent=2))
    
    # 2. Recovery balancing triggered by deaths
    director.recent_deaths = 3
    director.update(player_score=1)
    print("\n--- Frustrated / Recovery State ---")
    print(json.dumps(director.get_director_log(), indent=2))
    
    # 3. Exciting / Dominating State
    director.recent_deaths = 0
    director.survival_duration = 50.0
    director.update(player_score=15)
    print("\n--- Flow / Challenge Mode ---")
    print(json.dumps(director.get_director_log(), indent=2))
    
    # 4. AI Dominance High State
    director.update(player_score=2)
    # Force high AI dominance update
    log = director.direct_game(
        player_score=2,
        survival_duration=10.0,
        recent_deaths=0,
        ai_dominance=2.5,
        arena_congestion=15.0,
        player_movement_quality=90.0
    )
    print("\n--- AI Dominance / Balancing State ---")
    print(json.dumps(log, indent=2))

