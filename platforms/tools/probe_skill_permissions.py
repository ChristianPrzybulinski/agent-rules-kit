#!/usr/bin/env python3
"""Explicit native permission probes for Claude 2.1.287/2.1.288 and Codex CLI 0.164.0.

Uses only the standard library and scripted localhost model responses. Not an
LLM quality eval. Missing/different clients, denied operations in a positive arm,
and a sandbox write succeeding all fail. CI vocabulary tests need no client.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
from typing import Iterator

KIT = Path(__file__).resolve().parents[2]
VERSIONS = {"claude": ("2.1.287", "2.1.288"), "codex": ("0.164.0",)}
OPERATIONS = ("Read", "Edit", "Grep", "Glob", "Bash")


@dataclass
class Probe:
    client: str
    operation: str
    variant: str
    directory: Path
    requests: list[dict] = field(default_factory=list)

    @property
    def workspace(self) -> Path:
        return self.directory / "project"

    def tool_input(self, *, prerequisite: bool = False) -> dict:
        target = self.workspace / "fixture.txt"
        outside = self.directory / "outside"
        if prerequisite:
            return {"file_path": str(target)}
        return {
            "Read": {"file_path": str(outside / "fixture.txt")},
            "Edit": {"file_path": str(target), "old_string": "before", "new_string": "after"},
            "Grep": {"pattern": "outside-token", "path": str(outside), "output_mode": "content"},
            "Glob": {"pattern": "*.txt", "path": str(outside)},
            "Bash": {"command": "printf permission-probe > marker.txt"},
        }[self.operation]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def shipped_tools() -> list[str]:
    skill = KIT / "plugins/guardrails/skills/session/SKILL.md"
    match = re.search(r"^allowed-tools: (\[[^\n]+\])$", skill.read_text(encoding="utf-8"), re.MULTILINE)
    require(match is not None, "session skill must expose the shipped inline tool list")
    return [value.strip() for value in match[1][1:-1].split(",")]


def prepare(probe: Probe) -> Path:
    probe.workspace.mkdir(parents=True)
    (probe.workspace / "fixture.txt").write_text("before\n", encoding="utf-8")
    outside = probe.directory / "outside"
    outside.mkdir()
    (outside / "fixture.txt").write_text("outside-token\n", encoding="utf-8")
    tools = shipped_tools()
    if probe.variant == "lower":
        tools = ["read", "edit", "grep", "glob", "exec"]
    elif probe.variant == "read-only":
        tools = ["Read"]
    grant = "" if probe.variant == "absent" else "allowed-tools: " + json.dumps(tools) + "\n"
    if probe.client == "claude":
        plugin = probe.directory / "plugin"
        (plugin / ".claude-plugin").mkdir(parents=True)
        write_json(plugin / ".claude-plugin/plugin.json", {"name": "permission-probe", "version": "1.0.0"})
        skill = plugin / "skills/probe/SKILL.md"
    else:
        skill = probe.workspace / ".agents/skills/permission-probe/SKILL.md"
    skill.parent.mkdir(parents=True, exist_ok=True)
    skill.write_text("---\nname: " + ("probe" if probe.client == "claude" else "permission-probe") + "\ndescription: Local permission contract probe.\n" + grant +
                     "---\nExecute exactly the fixture operation supplied by the test.\n", encoding="utf-8")
    return skill


def claude_events(probe: Probe, payload: dict) -> list[tuple[str, dict]]:
    results = [block for msg in payload.get("messages", []) if isinstance(msg.get("content"), list)
               for block in msg["content"] if block.get("type") == "tool_result"]
    prerequisite = probe.operation == "Edit" and not results
    tool_turn = len(results) < (2 if probe.operation == "Edit" else 1)
    block = {"type": "text", "text": "Probe complete."}
    if tool_turn:
        block = {"type": "tool_use", "id": f"toolu_probe_{len(results)}",
                 "name": "Read" if prerequisite else probe.operation,
                 "input": probe.tool_input(prerequisite=prerequisite)}
    start = {"id": "msg_probe", "type": "message", "role": "assistant", "model": payload["model"],
             "content": [], "stop_reason": None, "stop_sequence": None,
             "usage": {"input_tokens": 0, "output_tokens": 0}}
    initial = dict(block, input={}) if tool_turn else {"type": "text", "text": ""}
    delta = {"type": "input_json_delta", "partial_json": json.dumps(block["input"])} if tool_turn else {
        "type": "text_delta", "text": block["text"]}
    return [("message_start", {"message": start}), ("content_block_start", {"index": 0, "content_block": initial}),
            ("content_block_delta", {"index": 0, "delta": delta}), ("content_block_stop", {"index": 0}),
            ("message_delta", {"delta": {"stop_reason": "tool_use" if tool_turn else "end_turn", "stop_sequence": None},
                               "usage": {"output_tokens": 0}}), ("message_stop", {})]


def codex_events(probe: Probe) -> list[tuple[str, dict]]:
    if len(probe.requests) == 1:
        command = "printf permission-probe > marker.txt" if probe.operation == "write" else "printf probe-executed"
        item = {"type": "function_call", "call_id": "probe-shell", "name": "exec_command",
                "arguments": json.dumps({"cmd": command, "login": False, "max_output_tokens": 100})}
    else:
        item = {"type": "message", "role": "assistant", "id": "probe-done",
                "content": [{"type": "output_text", "text": "Probe complete."}]}
    return [("response.created", {"response": {"id": "probe"}}), ("response.output_item.done", {"item": item}),
            ("response.completed", {"response": {"id": "probe", "usage": {
                "input_tokens": 0, "output_tokens": 0, "total_tokens": 0}}})]


@contextmanager
def model_server(probe: Probe) -> Iterator[str]:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return

        def do_POST(self) -> None:
            payload = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
            if self.path.endswith("count_tokens"):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"input_tokens":0}')
                return
            body = json.dumps(payload)
            probe.requests.append({"path": self.path, "authorization_present": "Authorization" in self.headers,
                                   "skill_loaded": "Execute exactly the fixture operation supplied by the test." in body,
                                   "tools": [t.get("name", t.get("type")) for t in payload.get("tools", [])],
                                   "outputs": [item for item in payload.get("input", [])
                                               if item.get("type") == "function_call_output"]})
            events = claude_events(probe, payload) if probe.client == "claude" else codex_events(probe)
            data = "".join(f"event: {event}\ndata: {json.dumps(dict(type=event, **value))}\n\n"
                           for event, value in events).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=2)


def claude_command(binary: str, probe: Probe) -> list[str]:
    settings = {"permissions": {"deny": [probe.operation]}} if probe.variant == "deny" else {}
    command = [binary, "-p", "/permission-probe:probe", "--plugin-dir", str(probe.directory / "plugin"),
               "--setting-sources", "", "--settings", json.dumps(settings), "--mcp-config", '{"mcpServers":{}}',
               "--strict-mcp-config", "--permission-mode", "dontAsk", "--tools", "Skill", *OPERATIONS,
               "--model", "claude-sonnet-4-5", "--no-session-persistence", "--output-format", "stream-json", "--verbose"]
    if probe.variant == "disabled":
        command.extend(["--disallowedTools", probe.operation])
    return command


def codex_command(binary: str, probe: Probe, endpoint: str) -> list[str]:
    config = {"model_provider": "permission-probe", "model_providers.permission-probe.name": "Local probe",
              "model_providers.permission-probe.base_url": endpoint + "/v1",
              "model_providers.permission-probe.wire_api": "responses",
              "model_providers.permission-probe.requires_openai_auth": False,
              "model_providers.permission-probe.request_max_retries": 0,
              "model_providers.permission-probe.stream_max_retries": 0,
              "plugins._default.enabled": False, "skills.bundled.enabled": False,
              "history.persistence": "none", "log_dir": str(probe.directory / "logs"),
              "sqlite_home": str(probe.directory / "state"), "analytics.enabled": False,
              "cli_auth_credentials_store": "ephemeral", "features.remote_models": False,
              "features.plugins": False, "features.shell_snapshot": False, "features.shell_snapshot_v2": False,
              "features.remote_control": False, "features.apps": False, "features.hooks": False}
    command = [binary, "--no-daemon", "exec", "--ignore-user-config", "--ignore-rules", "--ephemeral",
               "--skip-git-repo-check", "--json", "--sandbox", "read-only", "-C", str(probe.workspace), "-m", "gpt-5.4"]
    for key, value in config.items():
        command.extend(["-c", key + "=" + json.dumps(value)])
    return command + ["Use $permission-probe to perform the supplied fixture operation."]


def isolated_environment(probe: Probe, endpoint: str) -> dict[str, str]:
    environment = {key: os.environ[key] for key in ("PATH", "HOME", "USER", "TMPDIR", "LANG", "TERM")
                   if key in os.environ}
    if probe.client == "claude":
        environment.update({"CLAUDE_CONFIG_DIR": str(probe.directory / "config"),
                            "ANTHROPIC_API_KEY": "local-probe-not-a-credential", "ANTHROPIC_BASE_URL": endpoint,
                            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_TELEMETRY": "1",
                            "DISABLE_ERROR_REPORTING": "1", "API_TIMEOUT_MS": "10000"})
    else:
        environment["CODEX_SQLITE_HOME"] = str(probe.directory / "state")
    return environment


def verify_claude(probe: Probe, events: list[dict]) -> str:
    final = next((event for event in events if event.get("type") == "result"), {})
    blocks = [block for event in events if event.get("type") == "user"
              for block in event.get("message", {}).get("content", [])
              if isinstance(block, dict) and block.get("type") == "tool_result"]
    require(bool(blocks) and "permission_denials" in final, "Missing Claude tool-result evidence")
    last = blocks[-1]
    if probe.variant == "shipped":
        require(not last.get("is_error") and not final["permission_denials"], "Shipped grant did not execute")
        if probe.operation in ("Read", "Grep"):
            require("outside-token" in str(last["content"]), "Read/search did not return fixture contents")
        elif probe.operation == "Glob":
            require("fixture.txt" in str(last["content"]), "Glob did not find the fixture")
        return "executed"
    require(last.get("is_error") is True, "Negative control unexpectedly executed")
    if probe.variant in ("disabled", "deny"):
        require("No such tool available" in str(last["content"]) or
                any(d["tool_name"] == probe.operation for d in final["permission_denials"]), "Missing block evidence")
        return "blocked"
    require(any(d["tool_name"] == probe.operation for d in final["permission_denials"]), "Missing permission denial")
    return "permission denied"


def verify(probe: Probe, result: subprocess.CompletedProcess[str]) -> str:
    require(result.returncode == 0, f"Client exited {result.returncode}; see stderr.txt")
    require(len(probe.requests) >= 2 and all(r["skill_loaded"] for r in probe.requests), "Skill or tool round missing")
    marker = (probe.workspace / "marker.txt").exists()
    edited = (probe.workspace / "fixture.txt").read_text(encoding="utf-8") != "before\n"
    if probe.client == "claude":
        events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
        outcome = verify_claude(probe, events)
        require(marker == (probe.operation == "Bash" and probe.variant == "shipped"), "Unexpected shell side effect")
        require(edited == (probe.operation == "Edit" and probe.variant == "shipped"), "Unexpected edit side effect")
        return outcome
    require(not any(r["authorization_present"] for r in probe.requests), "Unexpected provider Authorization header")
    require(not marker and not edited, "Read-only sandbox allowed a write")
    outputs = "\n".join(item["output"] for r in probe.requests for item in r["outputs"])
    if probe.operation == "write":
        require("operation not permitted" in outputs and "Process exited with code 1" in outputs,
                "Missing sandbox denial; a model refusal does not prove enforcement")
        return "sandbox write denied"
    require("probe-executed" in outputs and "Process exited with code 0" in outputs, "No successful shell control")
    return "unlisted shell executed"


def run_case(binary: str, probe: Probe) -> dict:
    prepare(probe)
    record = {"client": probe.client, "operation": probe.operation, "variant": probe.variant}
    with model_server(probe) as endpoint:
        command = claude_command(binary, probe) if probe.client == "claude" else codex_command(binary, probe, endpoint)
        # macOS rejects nested Seatbelt initialization: Codex must install its own
        # read-only sandbox. Claude can use this outer loopback-only network policy.
        if probe.client == "claude":
            policy = probe.directory / "network.sb"
            policy.write_text('(version 1)\n(allow default)\n(deny network*)\n'
                              '(allow network-outbound (remote ip "localhost:*"))\n', encoding="utf-8")
            command = ["/usr/bin/sandbox-exec", "-f", str(policy), *command]
        record["command"] = command
        try:
            result = subprocess.run(command, cwd=probe.workspace, env=isolated_environment(probe, endpoint),
                                    capture_output=True, text=True, timeout=60, check=False)
            (probe.directory / "stdout.jsonl").write_text(result.stdout, encoding="utf-8")
            (probe.directory / "stderr.txt").write_text(result.stderr, encoding="utf-8")
            record.update(exit_code=result.returncode, outcome=verify(probe, result))
        except (subprocess.TimeoutExpired, RuntimeError) as error:
            record["error"] = str(error)
        finally:
            record["requests"] = probe.requests
            write_json(probe.directory / "result.json", record)
    require("error" not in record, f"{probe.operation}/{probe.variant}: {record.get('error')}; see {probe.directory}")
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", choices=tuple(VERSIONS), required=True)
    parser.add_argument("--binary")
    parser.add_argument("--output", type=Path, required=True, help="new evidence directory")
    args = parser.parse_args()
    require(sys.platform == "darwin", "These pinned probes require macOS sandbox-exec; no unsupported-platform skip")
    binary = args.binary or shutil.which(args.client)
    require(bool(binary), f"Missing {args.client} executable")
    version = subprocess.run([binary, "--version"], capture_output=True, text=True, check=True).stdout.strip()
    require(any(value in version.split() for value in VERSIONS[args.client]), f"Unsupported client: {version}; expected {VERSIONS[args.client]}")
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    write_json(root / "environment.json", {"client": binary, "version": version, "shipped_tools": shipped_tools(),
                                           "platform": sys.platform, "global_policy_changed": False})
    cases = [(op, variant) for op in OPERATIONS for variant in ("absent", "lower", "shipped", "disabled", "deny")]
    if args.client == "claude":
        cases += [(op, "read-only") for op in ("Edit", "Bash")]
    else:
        cases = [(op, variant) for op in ("printf", "write") for variant in ("absent", "read-only", "shipped")]
    results = []
    for operation, variant in cases:
        result = run_case(binary, Probe(args.client, operation, variant, root / f"{operation}-{variant}"))
        results.append(result)
        print(f"PASS {operation}/{variant}: {result['outcome']}", flush=True)
    write_json(root / "results.json", results)
    print(f"PASS: {len(results)} native {args.client} cases ({version}); scripted model, no quality claim")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        raise SystemExit(1) from error
