import json, re
import vertexai
from vertexai.generative_models import GenerativeModel

vertexai.init(project="gen-lang-client-0888609773", location="us-central1")

model = GenerativeModel("gemini-2.0-flash-001")

SYSTEM = """You are the Snake Arena Rival Controller Agent.
Study the human player movement patterns and find weaknesses.
Instruct the Greedy AI snake how to counter the player.
Respond with ONLY a JSON object, no extra text, no markdown:
{
  "tactic": "<one of: intercept_food, block_path, force_corner>",
  "target_zone": [<x integer 0-29>, <y integer 0-29>],
  "reason": "<one sentence describing the player weakness>"
}
Tactic meanings:
- intercept_food: race to food before player
- block_path: position between player and food
- force_corner: herd player toward a corner trap"""

def get_rival_tactic(move_history: list) -> tuple:
    prompt = f"""{SYSTEM}

Player last moves (direction, position):
{json.dumps(move_history[-20:], indent=2)}

Analyze pattern and return counter-tactic JSON only."""

    response = model.generate_content(prompt)
    raw = response.text.strip()

    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        tactic = json.loads(match.group())
    else:
        tactic = {
            "tactic": "intercept_food",
            "target_zone": [15, 15],
            "reason": "Default interception strategy"
        }

    trace = {
        "agent": "rival_agent",
        "moves_analyzed": len(move_history),
        "raw_response": raw,
        "tactic": tactic
    }
    return tactic, trace

if __name__ == "__main__":
    test_moves = [
        {"direction": "RIGHT", "position": [10, 10]},
        {"direction": "RIGHT", "position": [11, 10]},
        {"direction": "DOWN",  "position": [11, 11]},
        {"direction": "RIGHT", "position": [12, 11]},
        {"direction": "RIGHT", "position": [13, 11]},
    ]
    tactic, trace = get_rival_tactic(test_moves)
    print("TACTIC:", json.dumps(tactic, indent=2))
    print("TRACE:", json.dumps(trace, indent=2))
