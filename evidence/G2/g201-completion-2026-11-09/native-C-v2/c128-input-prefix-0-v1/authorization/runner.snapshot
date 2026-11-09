#!/usr/bin/env python3
"""Execute one exact, already-authored C128 completion plan. No prepare mode."""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import shlex
import subprocess
import sys
from pathlib import Path

GRANT_SCHEMA = "g201-completion-exact-go-v1"
PLAN_SCHEMA = "g201-completion-command-plan-v1"
CLAIM_RULE = "x-mode .claim alongside grant before first program command; fail closed if exists; no reuse/retry"
PRODUCER_ROLES = {"tool-identity", "assembly", "public-materializer", "compile", "simulation", "watchdog-receipt"}
RESERVED = {"frozen", "authorization", "logs", "checks", "progress.json", "source-inventory.json", "manifest.pending.json", "manifest.json", "manifest-binding.json"}


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    sha = hashlib.sha256()
    with Path(path).open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def binding(path):
    return {"path": str(path), "sha256": digest(path), "bytes": Path(path).stat().st_size}


def canonical_commands(commands):
    return hashlib.sha256(json.dumps(commands, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()


def absolute(value):
    require(isinstance(value, str), "path must be a string")
    path = Path(value)
    require(path.is_absolute() and str(path) == value and ".." not in path.parts, "path must be exact canonical absolute: " + value)
    return path


def checked_binding(item):
    path = absolute(item["path"])
    sha = item["sha256"]
    require(isinstance(sha, str) and len(sha) == 64 and all(c in "0123456789abcdef" for c in sha), "invalid SHA256: " + str(path))
    require(digest(path) == sha, "bound original changed: " + str(path))
    return {"path": str(path), "sha256": sha}


def verify_bindings(items):
    for item in items:
        require(digest(item["path"]) == item["sha256"], "bound file changed: " + item["path"])


def write_json(path, obj, exclusive=False):
    with Path(path).open("x" if exclusive else "w", encoding="utf-8") as out:
        json.dump(obj, out, indent=2, ensure_ascii=False)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def execute(grant_path):
    grant_path = absolute(str(grant_path))
    grant_binding = binding(grant_path)
    grant = read_json(grant_path)
    require(grant.get("schema") == GRANT_SCHEMA and grant.get("status") == "GO_EXACT_SINGLE_USE", "not an exact GO grant")
    require(grant.get("claim_rule") == CLAIM_RULE, "claim rule mismatch")
    case_id = grant["case_id"]
    require(isinstance(case_id, str) and case_id, "missing case ID")
    attempt = absolute(grant["attempt_path"])
    cwd = absolute(grant["cwd"])
    require(cwd.is_dir(), "approved cwd does not exist")
    require(not attempt.exists(), "attempt already exists; no reuse or retry")
    control_names = ("readiness", "runner", "command_plan", "review", "owner_scope", "runtime_binding")
    controls = [grant_binding] + [checked_binding(grant[name]) for name in control_names]
    require(str(Path(__file__).absolute()) == grant["runner"]["path"], "runner is not the exact approved path")
    plan = read_json(grant["command_plan"]["path"])
    ready = read_json(grant["readiness"]["path"])
    require(ready.get("commands", {}).get(case_id) == grant["command_plan"], "readiness must select the exact command_plan path/SHA for case")
    require(ready.get("runner") == grant["runner"], "readiness/grant runner mismatch")
    require(ready.get("owner_scope") == grant["owner_scope"], "readiness/grant owner_scope mismatch")
    require(ready.get("runtime_binding") == plan.get("runtime_binding") == grant["runtime_binding"], "readiness/plan/grant runtime_binding mismatch")
    require(plan.get("schema") == PLAN_SCHEMA and plan.get("case_id") == case_id, "plan schema/case mismatch")
    require("attempt_path" not in plan or plan["attempt_path"] == str(attempt), "plan/grant attempt path mismatch")
    require(isinstance(plan.get("files"), list) and isinstance(grant.get("files"), list), "plan/grant exact file inventories required")
    fields = ("path", "sha256", "snapshot_relative")
    require([{key: item[key] for key in fields} for item in plan["files"]] == [{key: item[key] for key in fields} for item in grant["files"]], "plan/grant file inventories differ")
    runtime = read_json(grant["runtime_binding"]["path"])
    require(isinstance(runtime.get("files"), list) and runtime["files"], "bound runtime file inventory required")
    inventory = {(item["path"], item["sha256"]) for item in grant["files"]}
    for item in [grant["runtime_binding"]] + runtime["files"]:
        require((item["path"], item["sha256"]) in inventory, "runtime file absent from approved inventory: " + item["path"])
    producers, checkers = plan["commands"], plan["checker_commands"]
    require(isinstance(producers, list) and producers and isinstance(checkers, list) and checkers, "producer and distinct checker arrays are required")
    require(canonical_commands(producers) == grant["command_plan_sha256"], "ordered producer command array SHA mismatch")
    require(sum(item.get("role") == "simulation" for item in producers) == 1, "exactly one simulation command is required")
    template = plan["manifest_template"]
    require(isinstance(template, dict) and isinstance(template["sources"], list) and isinstance(template["artifacts"], dict), "manifest template requires sources/artifacts")
    require(isinstance(template["capture"], dict) and isinstance(template["vcd_signals"], dict), "manifest template requires capture/vcd_signals")
    for key, wanted in (("schema", "g201-ac-execution-attempt-v1"), ("branch", "C128"), ("case", case_id)):
        require(key not in template or template[key] == wanted, "manifest template identity mismatch: " + key)
    for key in ("commands", "native_exit_code", "authorization", "execution_claim", "produced_files", "prepared_only"):
        require(key not in template, "runtime field cannot be supplied by template: " + key)

    snapshots = []
    originals = set()
    destinations = set()
    require(isinstance(grant["files"], list) and grant["files"], "exact file inventory is required")
    for item in grant["files"]:
        original = checked_binding(item)
        relative = item["snapshot_relative"]
        require(isinstance(relative, str) and relative, "empty snapshot_relative")
        rel = Path(relative)
        require(rel.parts and not rel.is_absolute() and str(rel) == relative and not ({".", ".."} & set(rel.parts)), "unsafe snapshot_relative: " + relative)
        frozen = attempt / "frozen" / rel
        require(original["path"] not in originals and str(frozen) not in destinations, "duplicate original/snapshot")
        originals.add(original["path"])
        destinations.add(str(frozen))
        snapshots.append({"original": original["path"], "path": str(frozen), "sha256": original["sha256"], "snapshot_relative": relative})
    snapshot_map = {item["path"]: item for item in snapshots}
    allowed_executables = originals | destinations
    output_paths = set()
    ids = set()
    for checker, commands in ((False, producers), (True, checkers)):
        for command in commands:
            ident = command["id"]
            require(isinstance(ident, str) and ident and all(c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-" for c in ident) and ident not in ids, "command id must be unique filename-safe ASCII")
            ids.add(ident)
            require(command["role"] == "checker" if checker else command["role"] in PRODUCER_ROLES, "invalid command role: " + ident)
            argv = command["argv"]
            require(isinstance(argv, list) and argv and all(isinstance(arg, str) and arg and "\0" not in arg for arg in argv), "argv must be exact nonempty strings: " + ident)
            require(str(absolute(argv[0])) in allowed_executables, "argv[0] must be an inventoried original tool or snapshot: " + ident)
            require(command["cwd"] == str(cwd), "command cwd differs from grant: " + ident)
            env = command["environment"]
            require(isinstance(env, dict) and all(isinstance(k, str) and k and "=" not in k and "\0" not in k and isinstance(v, str) and "\0" not in v for k, v in env.items()), "exact explicit environment required: " + ident)
            require(isinstance(command["outputs"], list), "outputs array required: " + ident)
            for output in command["outputs"]:
                path = absolute(output["path"])
                require(path.is_relative_to(attempt) and len(path.relative_to(attempt).parts) > 0, "output must be inside exact attempt: " + str(path))
                require(path.relative_to(attempt).parts[0] not in RESERVED, "output collides with runner-owned path: " + str(path))
                require(str(path) not in output_paths and isinstance(output["role"], str) and output["role"], "duplicate output or missing artifact role: " + str(path))
                output_paths.add(str(path))
            if checker:
                require(str(attempt / "manifest.json") in argv, "checker argv must consume exact completed manifest path: " + ident)
    for source in template["sources"]:
        require(source["path"] in snapshot_map, "manifest source must be an exact approved snapshot: " + source["path"])
    producer_output_paths = {item["path"] for command in producers for item in command["outputs"]}
    producer_log_paths = {str(attempt / "logs" / (command["id"] + suffix)) for command in producers for suffix in (".stdout.log", ".stderr.log")}
    allowed_artifacts = destinations | producer_output_paths | producer_log_paths | {str(attempt / "source-inventory.json")}
    for artifact in template["artifacts"].values():
        require(isinstance(artifact, dict) and artifact["path"] in allowed_artifacts, "manifest artifact must name a snapshot, producer output/log, or source inventory")

    # The exclusive sidecar is never removed or changed, even after failure.
    claim_path = grant_path.with_name(grant_path.name + ".claim")
    verify_bindings(controls)
    require(attempt.parent.is_dir() and not attempt.parent.is_symlink(), "attempt parent must be an existing non-symlink directory")
    write_json(claim_path, {"schema": "g201-completion-single-use-claim-v1", "claimed_utc": now(), "pid": os.getpid(), "grant": grant_binding, "case_id": case_id, "attempt_path": str(attempt)}, exclusive=True)
    claim_binding = binding(claim_path)
    attempt.mkdir(parents=False, exist_ok=False)
    progress_path = attempt / "progress.json"
    progress = {"schema": "g201-completion-progress-v1", "status": "SNAPSHOTTING", "case_id": case_id, "started_utc": now(), "grant": grant_binding, "runtime_binding": grant["runtime_binding"], "execution_claim": claim_binding, "commands": [], "checker_receipts": []}
    protected = []
    produced = []
    manifest_path = attempt / "manifest.json"
    manifest_binding = None

    def save_progress():
        write_json(progress_path, progress)

    def verify():
        verify_bindings(controls + [claim_binding] + protected + produced)
        for item in snapshots:
            require(digest(item["original"]) == item["sha256"], "original input changed: " + item["original"])
            require(digest(item["path"]) == item["sha256"], "frozen input changed: " + item["path"])
        if manifest_binding is not None:
            verify_bindings([manifest_binding])

    def filled(item):
        value = dict(item)
        actual = binding(absolute(value["path"]))
        require("sha256" not in value or value["sha256"] == actual["sha256"], "template artifact SHA mismatch: " + value["path"])
        value.update(actual)
        return value

    def run_command(command, checker=False):
        verify()
        ident = command["id"]
        stdout = attempt / "logs" / (ident + ".stdout.log")
        stderr = attempt / "logs" / (ident + ".stderr.log")
        for item in command["outputs"]:
            path = Path(item["path"])
            require(not path.exists(), "declared output already exists: " + str(path))
            path.parent.mkdir(parents=True, exist_ok=True)
        record = {"id": ident, "role": command["role"], "command": shlex.join(command["argv"]), "argv": command["argv"], "cwd": command["cwd"], "environment": dict(command["environment"]), "started_utc": now(), "exit_code": None, "outputs": []}
        if checker:
            record["consumed_completed_producer_manifest"] = manifest_binding
            write_json(attempt / "checks" / (ident + ".start.json"), record, exclusive=True)
        else:
            progress["commands"].append(record)
        progress["status"] = "CHECKING" if checker else "PRODUCING"
        progress["active_command"] = ident
        save_progress()
        error = None
        with stdout.open("x") as out, stderr.open("x") as err:
            try:
                # No shell, activation, substitution, inherited environment, or timeout.
                verify()
                record["exit_code"] = subprocess.run(command["argv"], cwd=command["cwd"], env=record["environment"], stdout=out, stderr=err, shell=False, check=False).returncode
            except BaseException as exc:
                error = exc
                record["exception"] = type(exc).__name__ + ": " + str(exc)
        record["finished_utc"] = now()
        record["stdout_log"] = binding(stdout)
        record["stderr_log"] = binding(stderr)
        produced.extend((record["stdout_log"], record["stderr_log"]))
        missing = []
        for item in command["outputs"]:
            if Path(item["path"]).is_file():
                output = {**binding(item["path"]), "role": item["role"]}
                record["outputs"].append(output)
                produced.append(output)
            else:
                missing.append(item["path"])
        record["missing_outputs"] = missing
        if checker:
            record["completed_producer_manifest_unchanged_after_checker"] = manifest_path.is_file() and digest(manifest_path) == manifest_binding["sha256"]
            receipt = attempt / "checks" / (ident + ".receipt.json")
            write_json(receipt, record, exclusive=True)
            protected.append(binding(receipt))
            progress["checker_receipts"].append(binding(receipt))
        save_progress()
        require(error is None, "command launch/interruption failure: " + ident + ": " + str(error))
        require(record["exit_code"] == 0, "command exited nonzero: " + ident + " (" + str(record["exit_code"]) + ")")
        require(not missing, "command omitted declared output: " + ident + ": " + repr(missing))
        verify()
        return record

    try:
        save_progress()
        for name in ("frozen", "authorization", "logs", "checks"):
            (attempt / name).mkdir()
        for item in snapshots:
            destination = Path(item["path"])
            destination.parent.mkdir(parents=True, exist_ok=True)
            require(not destination.exists(), "snapshot destination already exists")
            shutil.copy2(item["original"], destination)
            require(digest(destination) == item["sha256"] and digest(item["original"]) == item["sha256"], "input changed during snapshot: " + item["original"])
        authority_snapshots = []
        for name, control in zip(("grant",) + control_names, controls):
            destination = attempt / "authorization" / (name + ".snapshot")
            shutil.copyfile(control["path"], destination)
            require(digest(destination) == control["sha256"], "authority changed during snapshot: " + name)
            frozen_control = {**binding(destination), "original": control["path"]}
            protected.append(frozen_control)
            authority_snapshots.append(frozen_control)
        inventory_path = attempt / "source-inventory.json"
        write_json(inventory_path, {"schema": "g201-completion-source-inventory-v1", "files": snapshots, "authorization_snapshots": authority_snapshots}, exclusive=True)
        protected.append(binding(inventory_path))
        progress["frozen_utc"] = now()
        verify()
        records = [run_command(command) for command in producers]
        verify()
        manifest = dict(template)
        manifest.update(schema="g201-ac-execution-attempt-v1", branch="C128", case=case_id, frozen_utc=progress["frozen_utc"], completed_utc=now(), native_exit_code=next(record["exit_code"] for record in records if record["role"] == "simulation"), commands=records, authorization={"grant": grant_binding, **{name: grant[name] for name in control_names}}, execution_claim=claim_binding, prepared_only=False, produced_files=list(produced))
        manifest["sources"] = []
        for source in template["sources"]:
            original = snapshot_map[source["path"]]["original"]
            require("original" not in source or source["original"] == original, "template source original mismatch")
            manifest["sources"].append({**filled(source), "original": original})
        manifest["artifacts"] = {role: filled(item) for role, item in template["artifacts"].items()}
        verify()
        pending = attempt / "manifest.pending.json"
        write_json(pending, manifest, exclusive=True)
        pending.chmod(0o444)
        pending_sha = digest(pending)
        verify()
        os.link(pending, manifest_path)  # Atomic publication; never expose a partial manifest.
        pending.unlink()
        manifest_binding = binding(manifest_path)
        require(manifest_binding["sha256"] == pending_sha, "completed manifest changed at publication")
        binding_path = attempt / "manifest-binding.json"
        write_json(binding_path, {"schema": "g201-completion-completed-manifest-binding-v1", "completed_utc": now(), "manifest": manifest_binding}, exclusive=True)
        protected.append(binding(binding_path))
        progress["completed_producer_manifest"] = manifest_binding
        save_progress()
        for command in checkers:
            run_command(command, checker=True)
        verify()
        progress.update(status="COMPLETE", finished_utc=now())
        progress.pop("active_command", None)
        save_progress()
        print("COMPLETED_MANIFEST " + str(manifest_path))
        print("MANIFEST_SHA256 " + manifest_binding["sha256"])
        return 0
    except BaseException as exc:
        progress.update(status="FAILED", finished_utc=now(), error=type(exc).__name__ + ": " + str(exc))
        save_progress()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    command = sub.add_parser("execute")
    command.add_argument("grant", help="exact absolute grant.json path")
    args = parser.parse_args()
    try:
        return execute(args.grant)
    except Exception as exc:
        print(type(exc).__name__ + ": " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
