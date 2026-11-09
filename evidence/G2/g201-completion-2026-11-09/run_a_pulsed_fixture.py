#!/usr/bin/env python3
"""Run one reviewed exact A32 completion attempt. No old authority is imported."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess


def sha(path):
    value = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def bound(path):
    return {"path": str(path), "sha256": sha(path)}


def stamp():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value, *, exclusive=False):
    with Path(path).open("x" if exclusive else "w") as output:
        output.write(json.dumps(value, indent=2) + "\n")


def checked_file(item):
    path = Path(item["path"])
    if not path.is_file() or sha(path) != item["sha256"]:
        raise ValueError("frozen input changed: " + str(path))
    return path


def fixture(case_path, stimulus_path, tx_path):
    # Only public fixture fields are read. Expected words/outcomes never schedule DUT.
    case = json.loads(Path(case_path).read_text())
    config = case["fixture"]
    if (config["period_ps"], config["settled_ps"], config["clear_edges"],
            config["terminal_tail_edges"]) != (50000, 1, 2, 4):
        raise ValueError("unsupported public short fixture timing")
    if config["rx_drain_addresses"] != list(range(16)) or not 0 < config["run_edges"] <= 2044:
        raise ValueError("short fixed capture/16 drain contract")
    flags = {"rx_re":23, "stop":22, "begin_load":21, "image_we":20,
             "seal":19, "tx_we":18, "arm":17, "start":16}
    host = {}
    for event in config.get("host_events", []):
        tick = event["after_run_tick"]
        if tick in host or not 0 <= tick < config["run_edges"] + 4:
            raise ValueError("host event duplicate/outside fixed capture")
        if set(event) - set(flags) - {"after_run_tick", "rx_read_address"}:
            raise ValueError("unknown public host event")
        if event.get("rx_read_address", 0) != 0 or any(event.get(k, 0) not in (0, 1) for k in flags):
            raise ValueError("host event bit/address width")
        host[tick] = {k: event[k] for k in flags if k in event}
    peers = config["peer_events"]
    if [e["after_run_tick"] for e in peers] != sorted({e["after_run_tick"] for e in peers}):
        raise ValueError("peer events must be uniquely ordered")
    if any(not 0 <= e["after_run_tick"] < config["run_edges"] + 4 for e in peers):
        raise ValueError("peer event outside capture")
    value, oe = config["initial_peer_value"], config["initial_peer_oe"]
    state = dict.fromkeys(flags, 0)
    position, words = 0, []
    for tick in range(config["run_edges"] + 4):
        while position < len(peers) and peers[position]["after_run_tick"] <= tick:
            value, oe = peers[position]["peer_value"], peers[position]["peer_oe"]
            position += 1
        if not 0 <= value <= 255 or not 0 <= oe <= 255:
            raise ValueError("peer byte width")
        # Frozen independent host-events are one-clock pulses; peer levels hold.
        state = dict.fromkeys(flags, 0)
        state.update(host.get(tick, {}))
        words.append(sum(state[k] << bit for k, bit in flags.items()) | (value << 8) | oe)
    with Path(stimulus_path).open("x") as output:
        output.write("".join("%06x\n" % word for word in words))
    with Path(tx_path).open("x") as output:
        output.write("".join("%02x\n" % byte for byte in config["tx_bytes"]))
    print(json.dumps({"stimulus": bound(stimulus_path), "tx": bound(tx_path),
                      "rule": "case.fixture public fixed clock schedule only"}, sort_keys=True))


def watchdog_receipt(raw_path, output_path, manifest_path):
    manifest = json.loads(Path(manifest_path).read_text())
    raw = json.loads(Path(raw_path).read_text())
    native = [c for c in manifest["commands"] if c["role"] == "simulation"]
    benches = [s for s in manifest["sources"] if s["role"] == "testbench"]
    if len(native) != 1 or len(benches) != 1 or native[0]["exit_code"] != 0:
        raise ValueError("one successful native command and assertion TB required")
    # Counter values come from native JSON, never reconstructed as a pass.
    receipt = {k: raw[k] for k in ("case", "branch", "run_edges", "first_run_edge_id",
             "last_run_edge_id", "tail_edges_checked", "assertion_groups",
             "public_callback_records", "callback_policy")}
    receipt.update(schema="g201-ac-watchdog-native-assertion-receipt-v1",
                   testbench_source={k: benches[0][k] for k in ("path", "sha256")},
                   raw_success_log=native[0]["stdout_log"],
                   simulation_exit={"exit_code": native[0]["exit_code"],
                                    "stdout_log": native[0]["stdout_log"]},
                   native_raw_summary=bound(raw_path))
    write_json(output_path, receipt, exclusive=True)
    print(json.dumps(receipt, sort_keys=True))


def execute(readiness_path, case_id, grant_path):
    readiness_bytes = Path(readiness_path).read_bytes()
    readiness = json.loads(readiness_bytes)
    case = next(c for c in readiness["cases"] if c["case_id"] == case_id)
    grant = json.loads(Path(grant_path).read_text())
    if grant.get("schema") != "g201-completion-exact-go-v1" or grant.get("status") != "GO_EXACT_SINGLE_USE":
        raise ValueError("fresh exact parent GO required")
    if grant.get("claim_rule") != "x-mode .claim alongside grant before first program command; fail closed if exists; no reuse/retry":
        raise ValueError("GO changes exclusive single-use claim rule")
    for key, wanted in (("case_id", case_id), ("attempt_path", case["attempt_path"]),
                        ("command_plan_sha256", case["command_plan_sha256"]),
                        ("cwd", case["cwd"]), ("files", case["files"])):
        if grant.get(key) != wanted:
            raise ValueError("GO differs from exact reviewed " + key)
    for key, expected in (("readiness", Path(readiness_path).resolve()), ("runner", Path(__file__).resolve())):
        if checked_file(grant[key]).resolve() != expected:
            raise ValueError("GO selected different " + key)
    checked_file(grant["review"])
    checked_file(grant["owner_scope"])
    if grant["owner_scope"] != readiness["owner_scope"]:
        raise ValueError("GO changes approved owner scope")
    plan_path = checked_file(case["command_plan"])
    plan = json.loads(plan_path.read_text())
    commands_hash = hashlib.sha256(json.dumps(plan["commands"], sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if commands_hash != case["command_plan_sha256"]:
        raise ValueError("exact command array changed")
    if plan["attempt_path"] != case["attempt_path"] or plan["case_id"] != case_id:
        raise ValueError("plan case/attempt mismatch")
    for item in case["files"]:
        checked_file(item)
    attempt = Path(case["attempt_path"])
    if attempt.exists():
        raise ValueError("attempt already exists; never retry/reuse")
    claim = Path(str(grant_path) + ".claim")
    write_json(claim, {"grant": bound(grant_path), "case": case_id,
                     "attempt": str(attempt), "claimed_utc": stamp()}, exclusive=True)
    attempt.mkdir()
    (attempt / "images").mkdir()
    for directory in ("tmp", "home", "home/.cache", "home/.config"):
        (attempt / directory).mkdir(parents=True, exist_ok=True)
    sources, tools = [], []
    for item in case["files"]:
        source = checked_file(item)
        relative = Path(item["snapshot_relative"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("snapshot path escapes attempt")
        destination = attempt / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            raise ValueError("duplicate snapshot destination")
        shutil.copy2(source, destination)
        if sha(destination) != item["sha256"] or sha(source) != item["sha256"]:
            raise ValueError("input changed while snapshotting")
        identity = dict(path=str(destination), source=str(source), sha256=item["sha256"],
                        bytes=destination.stat().st_size, role=item["role"])
        (tools if item["role"] == "tool" else sources).append(identity)
    tool_identity = {"tools": tools, "recorded_before_commands_utc": stamp(),
        "environment_policy": "Each command receives its exact frozen env mapping; no parent environment inheritance.",
        "command_environments": [command["env"] for command in plan["commands"]],
        "environment_limits": ["Absolute project Python, native CLI wrappers and frozen805-file Python runtime/startup closure are hash-bound; OS/kernel/dynamic-loader/system-shared-library dependencies are not hermetic.",
                               "Tool copies preserve identity; executed absolute paths remain live and are rehashed before every command."]}
    write_json(attempt / "tool-identity.json", tool_identity, exclusive=True)
    manifest_path = attempt / "manifest.json"
    manifest = {"schema":"g201-ac-execution-attempt-v1", "branch":"A32", "case":case_id,
                "attempt_path":str(attempt), "frozen_utc":stamp(), "sources":sources,
                "native_exit_code":None, "commands":[], "artifacts":{}, "capture":case["capture"],
                "vcd_signals":readiness["vcd_signals"], "tool_identity":bound(attempt / "tool-identity.json"),
                "completion_authority":bound(grant_path), "command_plan":plan["commands"]}
    write_json(manifest_path, manifest, exclusive=True)
    producer_finished = False
    frozen_manifest = None
    retained = [bound(claim), bound(grant_path), bound(attempt / "tool-identity.json"),
                grant["readiness"], grant["runner"], grant["review"], grant["owner_scope"]]

    def changed_retained():
        return [item for item in retained
                if not Path(item["path"]).is_file() or sha(item["path"]) != item["sha256"]]

    for index, command in enumerate(plan["commands"]):
        if sha(grant_path) != json.loads(claim.read_text())["grant"]["sha256"]:
            raise ValueError("parent authority changed during attempt")
        for item in case["files"]:
            checked_file(item)
        for source in sources + tools:
            checked_file(source)
        changes = changed_retained()
        if changes:
            write_json(attempt / "stopped.json", {"reason":"retained evidence changed before command; no retry",
                       "changed":changes, "next_command":command["label"]}, exclusive=True)
            return 1
        checking = command["role"] == "checker"
        if checking and not producer_finished:
            artifacts = {}
            for role, path in plan["artifacts"].items():
                if not Path(path).is_file():
                    raise ValueError("missing producer artifact " + role)
                artifacts[role] = bound(path)
            manifest["artifacts"] = artifacts
            write_json(manifest_path, manifest)
            frozen_manifest = manifest_path.read_bytes()
            write_json(attempt / "checker-input-manifest.json",
                       {"path":str(manifest_path), "sha256":sha(manifest_path), "bytes":len(frozen_manifest)},
                       exclusive=True)
            retained.extend(artifacts.values())
            retained.append(bound(attempt / "checker-input-manifest.json"))
            producer_finished = True
        if checking and manifest_path.read_bytes() != frozen_manifest:
            raise ValueError("producer manifest changed before checker")
        out, err = attempt / (command["label"] + ".stdout.log"), attempt / (command["label"] + ".stderr.log")
        record = {"label":command["label"], "role":command["role"], "argv":command["argv"],
                  "command":shlex.join(command["argv"]), "cwd":command["cwd"],
                  "started_utc":stamp(), "environment":command["env"]}
        if checking:
            record["observed_manifest"] = bound(manifest_path)
        command_claim_path = attempt / ("command-claim-%02d.json" % index)
        write_json(command_claim_path, record, exclusive=True)
        retained.append(bound(command_claim_path))
        if not checking:
            manifest["commands"].append(record)
            write_json(manifest_path, manifest)
        with out.open("x") as stdout, err.open("x") as stderr:
            code = subprocess.run(command["argv"], cwd=command["cwd"], env=command["env"],
                                  stdout=stdout, stderr=stderr).returncode
        record.update(exit_code=code, finished_utc=stamp(), stdout_log=bound(out), stderr_log=bound(err),
                      outputs=[bound(path) for path in command.get("outputs", []) if Path(path).is_file()])
        record["outputs_complete"] = len(record["outputs"]) == len(command.get("outputs", []))
        record["retained_evidence_changes"] = changed_retained()
        record["input_identity_changes"] = [item for item in case["files"] + sources + tools
            if not Path(item["path"]).is_file() or sha(item["path"]) != item["sha256"]]
        if checking:
            record["observed_manifest_unchanged"] = manifest_path.read_bytes() == frozen_manifest
            checker_record_path = attempt / (command["label"] + "-command.json")
            write_json(checker_record_path, record, exclusive=True)
            retained.append(bound(checker_record_path))
            if not record["observed_manifest_unchanged"]:
                write_json(attempt / "stopped.json", {"command":record,
                    "reason":"checker changed completed producer manifest; no retry"}, exclusive=True)
                return 1
        else:
            if command["role"] == "simulation":
                manifest["native_exit_code"] = code
            write_json(manifest_path, manifest)
        retained.extend([record["stdout_log"], record["stderr_log"], *record["outputs"]])
        print(command["label"] + " exit=" + str(code), flush=True)
        if (code != 0 or not record["outputs_complete"] or record["retained_evidence_changes"]
                or record["input_identity_changes"]):
            write_json(attempt / "stopped.json", {"command":record, "reason":"failure retained; no retry"}, exclusive=True)
            return code if code else 1
    final_changes = changed_retained()
    final_input_changes = [item for item in case["files"] + sources + tools
        if not Path(item["path"]).is_file() or sha(item["path"]) != item["sha256"]]
    if final_changes or final_input_changes or manifest_path.read_bytes() != frozen_manifest:
        write_json(attempt / "stopped.json", {"reason":"final evidence/input identity changed; no retry",
                   "retained_evidence_changes":final_changes, "input_identity_changes":final_input_changes,
                   "manifest_unchanged":manifest_path.read_bytes() == frozen_manifest}, exclusive=True)
        return 1
    write_json(attempt / "completed.json", {"case":case_id, "producer_manifest":bound(manifest_path),
               "commands":len(plan["commands"]), "retained_evidence_count":len(retained),
               "final_retained_evidence_changes":[], "final_input_identity_changes":[],
               "completed_utc":stamp()}, exclusive=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    emit = commands.add_parser("emit-fixture")
    emit.add_argument("case", type=Path); emit.add_argument("stimulus", type=Path); emit.add_argument("tx", type=Path)
    receipt = commands.add_parser("watchdog-receipt")
    receipt.add_argument("raw", type=Path); receipt.add_argument("output", type=Path); receipt.add_argument("manifest", type=Path)
    run = commands.add_parser("execute")
    run.add_argument("readiness", type=Path); run.add_argument("case_id"); run.add_argument("grant", type=Path)
    args = parser.parse_args()
    if args.command == "emit-fixture":
        fixture(args.case, args.stimulus, args.tx); return 0
    if args.command == "watchdog-receipt":
        watchdog_receipt(args.raw, args.output, args.manifest); return 0
    return execute(args.readiness, args.case_id, args.grant)


if __name__ == "__main__":
    raise SystemExit(main())
