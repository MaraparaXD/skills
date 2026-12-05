"""Create a new synthetic git repository under the ignored local directory."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    path = ROOT / ".hub-local" / "fixture"
    path.mkdir(parents=True)
    (path / ".serena").mkdir()
    fixtures = {
        "fixture.py": 'def fixture_total(values: list[int]) -> int:\n    return sum(values)\n\nprint("debug marker")\n',
        ".serena/project.yml": "project_name: engineering-hub-fixture\nlanguages: [python]\nencoding: utf-8\nread_only: true\n",
        "rule.yml": 'rules:\n  - id: fixture-debug-marker\n    languages: [python]\n    severity: INFO\n    message: Remove debug marker\n    pattern: print("debug marker")\n',
        "promptfooconfig.yaml": 'prompts: ["Hello {{name}}"]\nproviders: [echo]\ntests:\n  - vars: {name: World}\n    assert:\n      - type: equals\n        value: Hello World\n',
        "components.json": '{"style":"new-york","rsc":false,"tsx":true,"tailwind":{"config":"","css":"app.css","baseColor":"neutral","cssVariables":true},"aliases":{"components":"@/components","utils":"@/lib/utils"}}\n',
    }
    for name, content in fixtures.items():
        (path / name).write_text(content, encoding="utf-8", newline="\n")
    subprocess.run(["git", "init", "--quiet", str(path)], check=True)
    print(path)


if __name__ == "__main__":
    main()
