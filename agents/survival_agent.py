# agents/survival_agent.py
from collections import deque
from constants import ALL_DIRS, GRID_COLS, GRID_ROWS

class SurvivalAgent:
    """
    Survival Agent:
    Role: Prevents trapping and maximizes reachable room/open space.
    Algorithm: BFS Flood Fill area counting.
    """
    def __init__(self):
        pass

    def evaluate_survival(self, start_pos: tuple, obstacles: set) -> int:
        """
        Runs a BFS flood-fill to count the number of reachable cells from start_pos.
        """
        if not (0 <= start_pos[0] < GRID_COLS and 0 <= start_pos[1] < GRID_ROWS) or start_pos in obstacles:
            return 0
            
        visited = {start_pos}
        queue = deque([start_pos])
        
        while queue:
            cx, cy = queue.popleft()
            for dx, dy in ALL_DIRS:
                nx, ny = cx + dx, cy + dy
                nb = (nx, ny)
                if 0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS and nb not in obstacles and nb not in visited:
                    visited.add(nb)
                    queue.append(nb)
                    
        return len(visited)

    def evaluate_all_moves(self, head: tuple, obstacles: set) -> dict:
        """
        Calculates reachable space for each candidate neighbor position from head.
        """
        hx, hy = head
        space_counts = {}
        
        for dx, dy in ALL_DIRS:
            nx, ny = hx + dx, hy + dy
            pos = (nx, ny)
            if 0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS and pos not in obstacles:
                space_counts[pos] = self.evaluate_survival(pos, obstacles)
            else:
                space_counts[pos] = 0
                
        return space_counts
