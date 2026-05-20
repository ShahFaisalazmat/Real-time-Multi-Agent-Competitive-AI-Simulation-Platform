import json, re
import vertexai
from vertexai.generative_models import GenerativeModel

vertexai.init(project="gen-lang-client-0888609773", location="us-central1")

model = GenerativeModel("gemini-2.0-flash-001")

SYSTEM = """You are the Snake Arena Difficulty Controller Agent.
Analyze player performance and make difficulty decisions.
You control 3 AI snakes: astar, greedy, minimax.
Respond with ONLY a JSON object, no extra text, no markdown:
{
  "speed_fps": <integer 8-16>,
  "active_ais": <list from ["astar","greedy","minimax"]>,
  "aggression_level": <integer 0-2>,
  "reason": "<one sentence explaining your decision>"
}
Rules:
- score_trend increasing fast = increase difficulty
- many deaths = ease off
- aggression_level: 0=passive, 1=normal, 2=intercepting
- always keep at least one AI active"""

def get_difficulty_decision(player_stats: dict) -> tuple:
    prompt = f"""{SYSTEM}

Player stats:
- Current score: {player_stats.get('score', 0)}
- Survival seconds: {player_stats.get('survival_seconds', 0)}
- Deaths this session: {player_stats.get('deaths', 0)}
- Score trend last 5: {player_stats.get('score_trend', [0,0,0,0,0])}

Return JSON decision only."""

    response = model.generate_content(prompt)
    raw = response.text.strip()

    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        decision = json.loads(match.group())
    else:
        decision = {
            "speed_fps": 12,
            "active_ais": ["astar", "greedy"],
            "aggression_level": 1,
            "reason": "Default settings applied"
        }

    trace = {
        "agent": "difficulty_agent",
        "input": player_stats,
        "raw_response": raw,
        "decision": decision
    }
    return decision, trace

if __name__ == "__main__":
    test_stats = {
        "score": 8,
        "survival_seconds": 45,
        "deaths": 2,
        "score_trend": [1, 2, 4, 6, 8]
    }
    decision, trace = get_difficulty_decision(test_stats)
    print("DECISION:", json.dumps(decision, indent=2))
    print("TRACE:", json.dumps(trace, indent=2))
