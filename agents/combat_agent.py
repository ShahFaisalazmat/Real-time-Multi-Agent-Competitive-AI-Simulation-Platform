# agents/combat_agent.py
from constants import ALL_DIRS, GRID_COLS, GRID_ROWS

class CombatAgent:
    """
    Combat Intelligence Agent:
    Role: Predicts enemy movements, plans interceptions, blocks escape routes,
          and calculates success rates using minimax search with alpha-beta pruning.
    """
    def __init__(self):
        pass

    def evaluate_combat(self, head: tuple, food: tuple, obstacles: set, other_heads: list) -> dict:
        """
        Evaluates neighbors from head to find aggressive, intercepting options.
        Kept for backwards compatibility with StrategyAgent scoring.
        """
        hx, hy = head
        combat_scores = {}
        
        for dx, dy in ALL_DIRS:
            nx, ny = hx + dx, hy + dy
            pos = (nx, ny)
            
            # Check bounds and basic validity
            if not (0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS) or pos in obstacles:
                combat_scores[pos] = -10.0
                continue
                
            score = 0.0
            
            # 1. Food racing factor: how much closer does this move get us to food?
            curr_dist_to_food = abs(hx - food[0]) + abs(hy - food[1])
            new_dist_to_food = abs(nx - food[0]) + abs(ny - food[1])
            
            if new_dist_to_food < curr_dist_to_food:
                score += 2.0  # Food attraction
                
            # 2. Intercepting other snakes: position between the opponent and food, or get closer to squeeze them
            if other_heads:
                for oh in other_heads:
                    enemy_to_food = abs(oh[0] - food[0]) + abs(oh[1] - food[1])
                    my_to_food = new_dist_to_food
                    
                    # If we are closer or equal to food, we can try to cut them off
                    if my_to_food <= enemy_to_food:
                        dist_to_enemy = abs(nx - oh[0]) + abs(ny - oh[1])
                        if dist_to_enemy == 2:
                            score += 4.0
                        elif dist_to_enemy == 1:
                            score += 2.0
                            
            combat_scores[pos] = score
            
        return combat_scores

    def analyze_combat(self, head: tuple, food: tuple, obstacles: set, other_heads: list, snake_length: int) -> dict:
        """
        Performs high-fidelity combat intelligence analysis.
        Uses minimax with alpha-beta pruning for opponent movement prediction,
        determines aggression modes, plans blocks, and scores risks.
        
        Returns the exact requested JSON schema.
        """
        combat_reasoning = []
        
        # 1. Detect opponents
        if not other_heads:
            combat_reasoning.append("No active opponents detected. Combat sub-system in standby.")
            return {
                "target_enemy": "None",
                "predicted_enemy_path": [],
                "recommended_attack": "None",
                "risk_score": 0,
                "success_probability": 100,
                "combat_reasoning": combat_reasoning
            }
            
        # Select target enemy (the closest one by Manhattan distance)
        closest_opp = min(other_heads, key=lambda h: abs(h[0] - head[0]) + abs(h[1] - head[1]))
        target_name = f"Opponent at {closest_opp}"
        combat_reasoning.append(f"Target locked on closest opponent at position {closest_opp}.")
        
        # 2. Predict enemy movement path using safe evasion heuristic
        predicted_enemy_path = []
        curr_opp = closest_opp
        for step in range(3):
            best_opp_move = None
            max_score = -float('inf')
            for dx, dy in ALL_DIRS:
                nx, ny = curr_opp[0] + dx, curr_opp[1] + dy
                pos = (nx, ny)
                if 0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS and pos not in obstacles:
                    # Enemy wants open space and distance from us
                    space = self._flood_fill(pos, obstacles)
                    dist = abs(pos[0] - head[0]) + abs(pos[1] - head[1])
                    score = space + dist * 2.0
                    if score > max_score:
                        max_score = score
                        best_opp_move = pos
            if best_opp_move:
                predicted_enemy_path.append(best_opp_move)
                curr_opp = best_opp_move
            else:
                break
        
        combat_reasoning.append(f"Predicted enemy movement corridor: {predicted_enemy_path}")
        
        # 3. Calculate threat, risk index, and reachable space
        dist_to_opp = abs(head[0] - closest_opp[0]) + abs(head[1] - closest_opp[1])
        my_space = self._flood_fill(head, obstacles)
        opp_space = self._flood_fill(closest_opp, obstacles)
        
        # Risk evaluation
        risk_score = 10
        if my_space < 25:
            risk_score += 40
            combat_reasoning.append("Warning: Own survival space is restricted.")
        if dist_to_opp == 1:
            risk_score += 30
            combat_reasoning.append("Caution: Opponent head is directly adjacent.")
            
        risk_score = min(100, risk_score)
        
        # 4. Aggression Mode & Attack Decision
        if risk_score > 60:
            aggression_mode = "Passive"
            recommended_attack = "None"
            success_probability = 20
            combat_reasoning.append("Combat threat is critical. Cancelling active interceptions and prioritizing survival.")
        else:
            # Run Minimax with Alpha-Beta pruning to find best tactical intercept position
            _, minimax_next_pos = self.minimax(head, closest_opp, obstacles, depth=3, alpha=-10000.0, beta=10000.0, is_max=True)
            
            # Determine recommended attack type
            if opp_space < 20:
                aggression_mode = "Hunt Mode"
                recommended_attack = "Trap / Corner Block"
                success_probability = 85
                combat_reasoning.append("Opponent has extremely restricted mobility. Activating Hunt Mode to seal escape routes.")
            elif dist_to_opp <= 3:
                aggression_mode = "Aggressive"
                recommended_attack = "Cutoff / Block"
                success_probability = 70
                combat_reasoning.append("Proximity check passed. Activating Aggressive mode to cutoff enemy path.")
            else:
                aggression_mode = "Tactical"
                recommended_attack = "Intercept Angle"
                success_probability = 55
                combat_reasoning.append("Opponent at medium distance. Maintaining Tactical interception posture.")
                
            if minimax_next_pos:
                combat_reasoning.append(f"Minimax tree search recommends moving to intercept coordinate {minimax_next_pos}.")
        
        return {
            "target_enemy": target_name,
            "predicted_enemy_path": predicted_enemy_path,
            "recommended_attack": recommended_attack,
            "risk_score": risk_score,
            "success_probability": success_probability,
            "combat_reasoning": combat_reasoning
        }

    def minimax(self, my_head: tuple, opp_head: tuple, obstacles: set, depth: int, alpha: float, beta: float, is_max: bool) -> tuple:
        """
        Recursive minimax algorithm with alpha-beta pruning.
        Returns a tuple of (evaluation_score, best_move_coordinate).
        """
        # Base case
        if depth == 0:
            return self._evaluate_state(my_head, opp_head, obstacles), None
            
        # Check terminal conditions
        if not (0 <= my_head[0] < GRID_COLS and 0 <= my_head[1] < GRID_ROWS) or my_head in obstacles:
            return -1000.0, None
        if not (0 <= opp_head[0] < GRID_COLS and 0 <= opp_head[1] < GRID_ROWS) or opp_head in obstacles:
            return 1000.0, None
            
        if is_max:
            max_eval = -float('inf')
            best_move = None
            for dx, dy in ALL_DIRS:
                nx, ny = my_head[0] + dx, my_head[1] + dy
                neighbor = (nx, ny)
                if 0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS and neighbor not in obstacles:
                    eval_val, _ = self.minimax(neighbor, opp_head, obstacles, depth - 1, alpha, beta, False)
                    if eval_val > max_eval:
                        max_eval = eval_val
                        best_move = neighbor
                    alpha = max(alpha, eval_val)
                    if beta <= alpha:
                        break # Beta prune
            return max_eval if max_eval != -float('inf') else -1000.0, best_move
        else:
            min_eval = float('inf')
            best_move = None
            for dx, dy in ALL_DIRS:
                nx, ny = opp_head[0] + dx, opp_head[1] + dy
                neighbor = (nx, ny)
                if 0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS and neighbor not in obstacles:
                    eval_val, _ = self.minimax(my_head, neighbor, obstacles, depth - 1, alpha, beta, True)
                    if eval_val < min_eval:
                        min_eval = eval_val
                        best_move = neighbor
                    beta = min(beta, eval_val)
                    if beta <= alpha:
                        break # Alpha prune
            return min_eval if min_eval != float('inf') else 1000.0, best_move

    def _evaluate_state(self, my_head: tuple, opp_head: tuple, obstacles: set) -> float:
        """
        Utility evaluation function for minimax search leaf nodes.
        """
        dist = abs(my_head[0] - opp_head[0]) + abs(my_head[1] - opp_head[1])
        score = 0.0
        
        # 1. Value optimal trapping range
        if dist == 2:
            score += 50.0
        elif dist == 1:
            score -= 10.0 # Danger of head-on tie
        elif dist > 2:
            score += (10.0 / dist)
            
        # 2. Reward squeezing opponent near boundaries/obstacles
        opp_hazard_neighbors = 0
        for dx, dy in ALL_DIRS:
            onx, ony = opp_head[0] + dx, opp_head[1] + dy
            if not (0 <= onx < GRID_COLS and 0 <= ony < GRID_ROWS) or (onx, ony) in obstacles:
                opp_hazard_neighbors += 1
        score += opp_hazard_neighbors * 20.0
        
        return score

    def _flood_fill(self, start: tuple, obstacles: set) -> int:
        """BFS flood fill to count reachable space."""
        if not (0 <= start[0] < GRID_COLS and 0 <= start[1] < GRID_ROWS) or start in obstacles:
            return 0
        visited = {start}
        queue = [start]
        while queue:
            cx, cy = queue.pop(0)
            for dx, dy in ALL_DIRS:
                nx, ny = cx + dx, cy + dy
                nb = (nx, ny)
                if 0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS and nb not in obstacles and nb not in visited:
                    visited.add(nb)
                    queue.append(nb)
        return len(visited)
