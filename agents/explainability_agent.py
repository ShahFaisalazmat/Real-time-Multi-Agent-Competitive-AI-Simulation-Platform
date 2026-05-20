# agents/explainability_agent.py
import json

class ExplainabilityAgent:
    """
    Explainability Agent:
    Role: Gathers telemetry and decisions from all agents and formats them into
          highly readable, step-by-step reasoning logs (Explainable AI / XAI).
    """
    def __init__(self):
        self.logs = []

    def log_tick(self, snake_id: int, snake_name: str, active_agents: list, priorities: list, 
                 selected_strategy: str, final_action: str, confidence: int, details: dict) -> dict:
        """
        Creates and registers a step-by-step explanation for a single tick.
        """
        log_entry = {
            "snake_id": snake_id,
            "snake_name": snake_name,
            "active_agents": active_agents,
            "priority_reasoning": priorities,
            "selected_strategy": selected_strategy,
            "final_action": final_action,
            "confidence": confidence,
            "execution_log": [
                f"Pathfinder Agent status: {details.get('pathfinder_status', 'Idle')}",
                f"Threat Analyst score: {details.get('threat_index', 0.0):.2f} (Lethality at head neighbors)",
                f"Survival cells reachable: {details.get('survival_cells', 0)} open spaces remaining",
                f"Combat Agent target distance: {details.get('combat_target_dist', -1)} moves away"
            ]
        }
        
        # Keep the logs bounded
        self.logs.append(log_entry)
        if len(self.logs) > 100:
            self.logs.pop(0)
            
        return log_entry

    def get_latest_log(self, snake_id: int) -> dict:
        for log in reversed(self.logs):
            if log["snake_id"] == snake_id:
                return log
        return {
            "active_agents": [],
            "priority_reasoning": ["System warming up"],
            "selected_strategy": "INIT",
            "final_action": "NONE",
            "confidence": 100,
            "execution_log": []
        }

    def get_commentary_log(self, snake_id: int) -> dict:
        """
        Converts the latest multi-agent tick data into simple, human-understandable live reasoning logs
        matching the user's exact requested JSON schema.
        """
        log = self.get_latest_log(snake_id)
        if not log or not log.get("active_agents"):
            return {
                "live_logs": ["System warming up. Diagnostic telemetry initializing."],
                "agent_interactions": ["Explainability Agent awaiting orchestrator signal."],
                "decision_summary": "System startup.",
                "player_friendly_explanation": "The AI is preparing for battle!"
            }

        live_logs = []
        agent_interactions = []
        
        # 1. Populate Live Logs based on reasoning logs and status
        pathfinder_status = ""
        for line in log.get("execution_log", []):
            if "Pathfinder" in line:
                pathfinder_status = line
                if "Optimal" in line:
                    live_logs.append("Pathfinder Agent identified an optimal safe route to target.")
                else:
                    live_logs.append("Pathfinder Agent rejected unsafe paths due to hazard blocks.")
            elif "Threat" in line:
                threat_score = 0.0
                try:
                    threat_score = float(line.split("score:")[1].split("(")[0].strip())
                except:
                    pass
                if threat_score > 0.4:
                    live_logs.append("Threat Analysis Agent detected highly dangerous enemy movement corridor.")
                else:
                    live_logs.append("Threat Analysis Agent confirmed low immediate collision risk.")
            elif "Survival" in line:
                cells = 0
                try:
                    cells = int(line.split("reachable:")[1].split("open")[0].strip())
                except:
                    pass
                if cells < 20:
                    live_logs.append("Survival Agent activated emergency mode due to shrinking safe space.")
                else:
                    live_logs.append(f"Survival Agent confirmed {cells} safe reachable cells.")
            elif "Combat" in line:
                if "moves" in line and "-" not in line:
                    live_logs.append("Combat Intelligence Agent calculated an aggressive interception path.")
                else:
                    live_logs.append("Combat Agent running tactical observation mode.")

        for prio in log.get("priority_reasoning", []):
            if "escape" in prio.lower() or "survival" in prio.lower():
                live_logs.append("Survival mode activated due to surrounding hazard restrictions.")
            if "aggressive" in prio.lower():
                live_logs.append("Combat Agent flagged highly favorable interception opportunity.")

        # Remove duplicate live log descriptions to keep it extremely concise
        live_logs = list(dict.fromkeys(live_logs))

        # 2. Build Agent Interactions list showing collaboration
        if "Pathfinder Agent" in log["active_agents"] and "Survival Agent" in log["active_agents"]:
            agent_interactions.append("Pathfinder Agent submitted candidate paths to Survival Agent for flood fill validation.")
        if "Threat Analysis Agent" in log["active_agents"] and "Strategy Agent" in log["active_agents"]:
            agent_interactions.append("Threat Analysis Agent supplied collision coordinates to prune Strategy Agent direction weights.")
        if "Combat Agent" in log["active_agents"]:
            agent_interactions.append("Combat Agent negotiated with Strategy Agent to elevate intercept priority over food chasing.")

        # 3. Decision Summary & Player Friendly Commentary
        strategy = log.get("selected_strategy", "DEFENSIVE_SURVIVAL")
        action = log.get("final_action", "UP")
        
        if strategy == "DEFENSIVE_SURVIVAL":
            decision_summary = f"Strategy shifted to DEFENSIVE_SURVIVAL. Executed {action} maneuver."
            player_friendly_explanation = f"I'm feeling cornered, so I chose {action} to find safety and avoid crashing!"
        else:
            decision_summary = f"Strategy optimized for AGGRESSIVE_COMBAT. Executed {action} intercept."
            player_friendly_explanation = f"Everything is safe! Heading {action} to block my opponent and grab some food!"

        return {
            "live_logs": live_logs[:4],
            "agent_interactions": agent_interactions,
            "decision_summary": decision_summary,
            "player_friendly_explanation": player_friendly_explanation
        }

if __name__ == "__main__":
    import json
    print("Explainability and Commentary Agent self-test starting...")
    agent = ExplainabilityAgent()
    
    # Simulate a defensive tick log
    agent.log_tick(
        snake_id=1,
        snake_name="Test AI",
        active_agents=["Strategy Agent", "Pathfinder Agent", "Threat Analysis Agent", "Survival Agent"],
        priorities=[
            "High hazard risk, restricted space, or survival alert active. Prioritizing escape.",
            "Survival mode activated due to shrinking safe area."
        ],
        selected_strategy="DEFENSIVE_SURVIVAL",
        final_action="LEFT",
        confidence=80,
        details={
            "pathfinder_status": "No safe path to food (HIGH danger)",
            "threat_index": 0.8,
            "survival_cells": 12,
            "combat_target_dist": -1
        }
    )
    
    print("\n--- Defensive State Commentary ---")
    print(json.dumps(agent.get_commentary_log(snake_id=1), indent=2))
    
    # Simulate an aggressive tick log
    agent.log_tick(
        snake_id=1,
        snake_name="Test AI",
        active_agents=["Strategy Agent", "Pathfinder Agent", "Threat Analysis Agent", "Survival Agent", "Combat Agent"],
        priorities=[
            "Safe environment verified. Engaging aggressive food capture.",
            "Combat agent identified interception opportunity."
        ],
        selected_strategy="AGGRESSIVE_COMBAT",
        final_action="UP",
        confidence=95,
        details={
            "pathfinder_status": "Optimal path found (LOW danger)",
            "threat_index": 0.0,
            "survival_cells": 150,
            "combat_target_dist": 4
        }
    )
    
    print("\n--- Aggressive State Commentary ---")
    print(json.dumps(agent.get_commentary_log(snake_id=1), indent=2))

