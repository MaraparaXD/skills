"""Validate and prepare bounded, hand-reviewed work packets."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def prepare(policy, tasks):
    if (
        policy.get("schema_version") != 1
        or policy["max_parallel"] != 1
        or policy["worker_access"] != "read_only"
        or policy["allow_worker_delegation"] is not False
        or policy["requires_provider_allowance_confirmation"] is not True
        or not 1 <= policy["max_tasks"] <= 2
        or not 1 <= policy["max_task_characters"] <= 4000
        or not 1 <= policy["max_result_characters"] <= 3000
    ):
        raise ValueError("Delegation policy must remain sequential, bounded and read-only")
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= policy["max_tasks"]:
        raise ValueError("Plan must contain one or two tasks")
    used = set()
    packets = []
    for task in tasks:
        role = task["role"]
        provider = policy["roles"].get(role)
        prompt = task["prompt"]
        if set(task) != {"role", "prompt"} or provider not in {"codex", "claude", "gemini"}:
            raise ValueError("Unknown role or unsupported task fields")
        if provider in used or provider == policy["coordinator"]:
            raise ValueError("A worker may appear only once and must differ from the coordinator")
        if not isinstance(prompt, str) or not 1 <= len(prompt.strip()) <= policy["max_task_characters"]:
            raise ValueError("Task prompt is empty or over budget")
        used.add(provider)
        packets.append({"agent": provider, "role": role, "task": prompt.strip(),
                        "max_result_characters": policy["max_result_characters"],
                        "expected_result": "Findings, one evidence reference per finding, and verification gaps."})
    return packets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="JSON list of role and prompt pairs")
    args = parser.parse_args()
    policy = json.loads((ROOT / "config/local/delegation.json").read_text(encoding="utf-8"))
    tasks = json.loads(args.plan.read_text(encoding="utf-8"))
    try:
        packets = prepare(policy, tasks)
    except (ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps({"status": "prepared_requires_operator_and_allowance_confirmation",
                      "coordinator": policy["coordinator"], "packets": packets}, indent=2))


if __name__ == "__main__":
    main()
