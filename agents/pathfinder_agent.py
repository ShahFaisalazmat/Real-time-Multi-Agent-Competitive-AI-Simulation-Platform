# agents/pathfinder_agent.py
import heapq
from constants import ALL_DIRS, GRID_COLS, GRID_ROWS

class PathfinderAgent:
    """
    Pathfinder Agent:
    Role: Finds the safest path toward food, predicts future trap situations,
          maximizes reachable safe area, and switches to survival mode if danger increases.
    Algorithm: A* Search + BFS Flood Fill Analysis.
    """
    def __init__(self):
        pass

    def get_path(self, start: tuple, goal: tuple, obstacles: set) -> list:
        """
        Standard A* shortest path to goal avoiding obstacles.
        """
        if start == goal:
            return [start]
            
        open_heap = []
        heapq.heappush(open_heap, (0, start))
        
        came_from = {start: None}
        g_score = {start: 0}
        
        while open_heap:
            _, current = heapq.heappop(open_heap)
            
            if current == goal:
                return self._reconstruct_path(came_from, current)
                
            for neighbor in self._neighbors(current, obstacles):
                tentative_g = g_score[current] + 1
                
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    f = tentative_g + self._manhattan(neighbor, goal)
                    heapq.heappush(open_heap, (f, neighbor))
                    came_from[neighbor] = current
                    
        return []

    def analyze_path_and_survival(self, head: tuple, food: tuple, obstacles: set, snake_length: int, other_heads: list = None) -> dict:
        """
        Performs comprehensive pathfinding and survival analysis.
        Objectives:
        1. Find safest path toward food (using A* search with dynamic obstacle prediction)
        2. Avoid collisions and dead zones
        3. Predict future trap situations (BFS flood fill to count reachable space)
        4. Maximize reachable safe area
        5. Switch into survival mode if danger increases
        
        Returns a dictionary matching the user's exact requested JSON schema.
        """
        reasoning_logs = []
        
        # 1. Dynamic Obstacle Prediction
        dynamic_obstacles = set()
        if other_heads:
            for oh in other_heads:
                for dx, dy in ALL_DIRS:
                    nx, ny = oh[0] + dx, oh[1] + dy
                    if 0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS:
                        dynamic_obstacles.add((nx, ny))
            reasoning_logs.append(f"Predicted {len(dynamic_obstacles)} high-risk dynamic threat zones from opponent movements.")

        # Combined obstacles for safe path search
        safe_search_obstacles = obstacles | dynamic_obstacles
        
        # Try to find a path using A* that avoids both static and dynamic obstacles
        path = self.get_path(head, food, safe_search_obstacles)
        path_type = "safest (dynamic avoidance)"
        
        # Fallback to standard obstacles if no dynamic-safe path is found
        if not path:
            path = self.get_path(head, food, obstacles)
            path_type = "standard (static only)"
            if path:
                reasoning_logs.append("No path found avoiding dynamic threats; falling back to standard static obstacle path.")
        
        # Verify the safety of the path (avoiding dead zones and traps)
        if path and len(path) >= 2:
            next_step = path[1]
            projected_space = self._flood_fill(next_step, obstacles)
            
            # If the next step traps us (space < snake_length), reject the path
            if projected_space < snake_length:
                reasoning_logs.append(f"A* path found, but rejected because it leads to a trap/dead zone (only {projected_space} reachable cells).")
                path = []
            else:
                # Risk assessment
                # Danger level: HIGH if space is low, MEDIUM if close to limit, LOW if highly open
                if projected_space < snake_length * 1.5:
                    danger_level = "MEDIUM"
                    survival_mode = False
                    reasoning_logs.append(f"Path to food identified ({path_type}), but projected space is restricted.")
                else:
                    danger_level = "LOW"
                    survival_mode = False
                    reasoning_logs.append(f"Safe path to food identified ({path_type}) via A* search.")
                
                reasoning_logs.append(f"Reachable area score: {projected_space} cells.")
                
                return {
                    "path_found": True,
                    "selected_path": path,
                    "danger_level": danger_level,
                    "reachable_area_score": projected_space,
                    "survival_mode": survival_mode,
                    "reasoning_logs": reasoning_logs
                }
        
        # 3. No Safe Path / Trap Predicted → Activate Survival Mode
        reasoning_logs.append("No safe A* path to food exists or trap predicted. Activating Survival Mode.")
        
        best_neighbor = None
        best_space = -1
        
        # Pick the neighbor that maximizes reachable space, breaking ties by avoiding dynamic obstacles
        for dx, dy in ALL_DIRS:
            nx, ny = head[0] + dx, head[1] + dy
            neighbor = (nx, ny)
            if 0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS and neighbor not in obstacles:
                space = self._flood_fill(neighbor, obstacles)
                # Apply a slight penalty if the cell is in a dynamic obstacle zone to break ties
                score = space - (0.1 if neighbor in dynamic_obstacles else 0)
                if score > best_space:
                    best_space = score
                    best_neighbor = neighbor
        
        # Re-evaluate the true space of the selected neighbor
        true_space = int(best_space) if best_neighbor else 0
        selected_path = [head, best_neighbor] if best_neighbor else [head]
        
        # Danger level classification
        if true_space < snake_length:
            danger_level = "HIGH"
            reasoning_logs.append("CRITICAL DANGER: Trapped state predicted! Survival space is less than body length.")
        elif true_space < snake_length * 2:
            danger_level = "MEDIUM"
            reasoning_logs.append("Caution: Escape route found, but room is restricted.")
        else:
            danger_level = "LOW"
            reasoning_logs.append("Defensive maneuver active. Safe open area identified.")
            
        reasoning_logs.append(f"Emergency survival maneuver initiated toward maximum reachable area ({true_space} cells).")
        
        return {
            "path_found": False,
            "selected_path": selected_path,
            "danger_level": danger_level,
            "reachable_area_score": true_space,
            "survival_mode": True,
            "reasoning_logs": reasoning_logs
        }


    # ------------------------------------------------------------------
    #  Internal Helpers
    # ------------------------------------------------------------------
    def _reconstruct_path(self, came_from: dict, current: tuple) -> list:
        path = []
        while current is not None:
            path.append(current)
            current = came_from[current]
        path.reverse()
        return path

    def _neighbors(self, pos: tuple, obstacles: set) -> list:
        px, py = pos
        result = []
        for dx, dy in ALL_DIRS:
            nx, ny = px + dx, py + dy
            if 0 <= nx < GRID_COLS and 0 <= ny < GRID_ROWS and (nx, ny) not in obstacles:
                result.append((nx, ny))
        return result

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

    def _manhattan(self, a: tuple, b: tuple) -> int:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])
