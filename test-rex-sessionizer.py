#!/usr/bin/env python3
"""Run with: python3 test-rex-sessionizer.py (no running Rex app required)."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "bin/rex-sessionizer"

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    project = root / "project with spaces"
    project.mkdir()
    log = root / "calls.jsonl"
    rex = root / "rex"
    rex.write_text(f"#!{sys.executable}\n" + '''
import json, os, sys
args = sys.argv[1:]
with open(os.environ["CALL_LOG"], "a") as log:
    log.write(json.dumps(args) + "\\n")
if args == ["client", "ls", "--json"]:
    print(json.dumps({"clients": [
        {"client_id": "cli", "info": {"kind": "cli"}, "connection_state": "connected"},
        *[{"client_id": "app", "info": {"kind": "app"}, "connection_state": "connected"}]
          * int(os.environ.get("APPS", "1"))
    ]}))
elif args == ["ls", "--json"]:
    if os.environ.get("FAIL_LIST"):
        sys.exit(1)
    print(json.dumps({"sessions": [{"session_id": "existing", "label": "project with spaces"}]
          if os.environ.get("EXISTING") else []}))
elif args[0] == "new":
    print(json.dumps({"session_id": "created"}))
elif args[:3] != ["-C", os.environ.get("REX_CLIENT", "app"), "do"]:
    sys.exit("Unexpected command: " + str(args))
''')
    rex.chmod(0o755)
    fzf = root / "fzf"
    fzf.write_text("#!/bin/sh\nexit 130\n")
    fzf.chmod(0o755)
    env = {key: value for key, value in os.environ.items() if key != "REX_CLIENT"}
    env.update(PATH=f"{root}:{env['PATH']}", CALL_LOG=str(log), HOME=str(root))
    (root / "projects").mkdir()

    def run(arguments, **overrides):
        log.write_text("")
        result = subprocess.run(["bash", str(SCRIPT), *map(str, arguments)],
                                env=env | overrides, capture_output=True, text=True)
        try:
            calls = [json.loads(line) for line in log.read_text().splitlines()]
        except (OSError, ValueError) as error:
            raise AssertionError("Invalid mock Rex call log") from error
        return result, calls

    result, calls = run([project])
    assert result.returncode == 0, result.stderr
    assert ["new", project.name, "-c", str(project.resolve()), "--json"] in calls
    assert calls[-1] == ["-C", "app", "do", "session.select", "session_id=created"]

    result, calls = run([project], EXISTING="1")
    assert result.returncode == 0, result.stderr
    assert not any(call[0] == "new" for call in calls)
    assert calls[-1][-1] == "session_id=existing"

    result, calls = run([project], REX_CLIENT="chosen")
    assert result.returncode == 0, result.stderr
    assert ["client", "ls", "--json"] not in calls
    assert calls[-1][1] == "chosen"

    for count in ("0", "2"):
        result, calls = run([project], APPS=count)
        assert result.returncode != 0
        assert not any(call[0] == "new" for call in calls)

    result, calls = run([project], FAIL_LIST="1")
    assert result.returncode != 0
    assert not any(call[0] == "new" for call in calls)

    result, calls = run([root / "missing"])
    assert result.returncode != 0 and not calls
    result, calls = run([])
    assert result.returncode == 0 and not calls

print("rex-sessionizer checks passed")
