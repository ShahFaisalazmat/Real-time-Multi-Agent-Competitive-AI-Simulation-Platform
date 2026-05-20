# agents/threat_analysis_agent.py
from constants import ALL_DIRS, GRID_COLS, GRID_ROWS

class ThreatAnalysisAgent:
    """
    Threat Analysis Agent:
    Role: Evaluates the risk and hazard levels of surrounding cells.
    Predicts opponent intercept/collision threats and environmental hazards.
    """
    def __init__(self):
        pass

    def evaluate_threats(self, head: tuple, obstacles: set, other_heads: list) -> dict:
        """
        Evaluates potential directions from head.
        Returns a dict of candidate neighbor positions mapped to threat scores (0.0 = Safe, 1.0 = Lethal).
        """
        hx, hy = head
        threats = {}
        
        for dx, dy in ALL_DIRS:
            nx, ny = hx + dx, hy + dy
            pos = (nx, ny)
            
            # 1. Out of bounds or inside obstacle is immediately lethal (1.0)
            if not (0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS) or pos in obstacles:
                threats[pos] = 1.0
                continue
                
            # Start with a base clean score
            threat_score = 0.0
            
            # 2. Check proximity to other snakes' heads (potential head-on collision or cut-off)
            for oh in other_heads:
                dist = abs(nx - oh[0]) + abs(ny - oh[1])
                if dist == 0:
                    # Direct collision on next turn
                    threat_score = max(threat_score, 0.95)
                elif dist == 1:
                    # Opponent can step into this cell next turn (high head-on conflict)
                    threat_score = max(threat_score, 0.7)
                elif dist == 2:
                    # Opponent is 2 steps away
                    threat_score = max(threat_score, 0.3)
                    
            # 3. Check for wall/obstacle proximity (narrow space hazard)
            wall_neighbors = 0
            for ndx, ndy in ALL_DIRS:
                nnx, nny = nx + ndx, ny + ndy
                nn_pos = (nnx, nny)
                if not (0 <= nnx < GRID_COLS and 0 <= nny < GRID_ROWS) or nn_pos in obstacles:
                    wall_neighbors += 1
            
            # Proportional hazard for being squeezed into tight corridors
            if wall_neighbors >= 3:
                threat_score = max(threat_score, 0.8) # Corner/dead end
            elif wall_neighbors == 2:
                threat_score = max(threat_score, 0.4) # Corridor
                
            threats[pos] = threat_score
            
        return threats
