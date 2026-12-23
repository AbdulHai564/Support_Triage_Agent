import json
import time
from pathlib import Path

import groq
from langgraph.checkpoint.memory import MemorySaver

from app.pipeline import build_graph

EVAL_FILE = Path("evals/golden_tickets.jsonl")
RESULTS_FILE = Path("evals/results.json")
SLEEP_SECONDS = 12  # keeps classify + draft under Groq's 8,000 TPM limit
MAX_RETRIES = 3

ACTION_MAP = {
    "PREPARE DRAFT": "send_draft",
    "SEND TO HUMAN": "human_review",
    "ignore_spam": "ignore_spam",
}


def load_tickets(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def invoke_with_retry(app, payload: dict, config: dict) -> dict:
    for attempt in range(MAX_RETRIES):
        try:
            return app.invoke(payload, config=config)
        except groq.RateLimitError as e:
            if attempt == MAX_RETRIES - 1:
                raise
            wait = 5 * (attempt + 1)
            print(f"  Rate limit hit ({e}); retrying in {wait}s...")
            time.sleep(wait)


def run_eval():
    tickets = load_tickets(EVAL_FILE)
    app = build_graph(MemorySaver())

    results = []
    passed = 0
    total_checked = 0

    for i, t in enumerate(tickets):
        config = {"configurable": {"thread_id": f"eval-{t['id']}"}}
        state = invoke_with_retry(
            app,
            {"subject": t["subject"], "body": t["body"]},
            config=config,
        )

        ticket_obj = state.get("ticket")
        action = state.get("action")
        reason = state.get("reason")
        category = getattr(ticket_obj, "category", None)
        confidence = getattr(ticket_obj, "confidence", None)
        normalized_action = ACTION_MAP.get(action, action)

        row = {
            "id": t["id"],
            "type": t.get("type"),
            "category": category,
            "confidence": confidence,
            "action": action,
            "normalized_action": normalized_action,
            "reason": reason,
        }

        expected_action = t.get("expected_action")
        if expected_action is not None:
            total_checked += 1
            row["expected_action"] = expected_action
            row["passed"] = normalized_action == expected_action
            if row["passed"]:
                passed += 1

        results.append(row)
        status = "PASS" if row.get("passed") else "FAIL"
        print(f"[{t['id']}] {status} | {t.get('type', ''):<9} | cat={category} ({confidence}) | action={action} | {reason}")

        if i < len(tickets) - 1:
            time.sleep(SLEEP_SECONDS)

    RESULTS_FILE.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nDone: {len(results)} tickets saved to {RESULTS_FILE}")
    if total_checked:
        print(f"Accuracy (action): {passed}/{total_checked} ({passed / total_checked:.1%})")


if __name__ == "__main__":
    run_eval()
