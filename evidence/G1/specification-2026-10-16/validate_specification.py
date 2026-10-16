#!/usr/bin/env python3
"""Check G1 document traceability and budget arithmetic; does not test hardware."""
import hashlib
import json
import math
from pathlib import Path

root = Path(__file__).resolve().parents[3]
here = Path(__file__).resolve().parent
bounds = json.loads((here / "project-bounds.json").read_text())
matrix = json.loads((here / "verification-matrix.json").read_text())
preserved = json.loads((here / "preexisting-worktree.json").read_text())
fmin = bounds["clock_nominal_hz"] * (1 - bounds["clock_tolerance_ppm"] / 1e6)
fmax = bounds["clock_nominal_hz"] * (1 + bounds["clock_tolerance_ppm"] / 1e6)
rows = matrix["requirements"]
checks = {}
def check(name, result, detail):
    checks[name] = {"pass": bool(result), "detail": detail}

check("complete_unique_requirement_ids", sorted(r["requirement_id"] for r in rows) == [f"REQ-{i:03d}" for i in range(1, 29)], "28 IDs preserved")
check("all_must_obligations", sum(r["priority"] == "Must" for r in rows) == 26 and all(r["obligations"] for r in rows if r["priority"] == "Must"), "26 Must requirements have planned obligations")
required = ["id", "method", "environment", "pass_condition", "failure_or_negative_case", "planned_artifact", "stage"]
check("obligations_have_failure_and_environment", all(all(o.get(k) for k in required) for r in rows for o in r["obligations"]), "Method, assumptions, pass/fail and artifact required")
check("source_keys_present_not_authenticated", all(r["source_revisions"] and all(s in matrix["sources"] for s in r["source_revisions"]) for r in rows), "Source identities/revisions assigned, including source-authentication limitation")
check("no_design_execution_claim", all(r["execution_state"] == "Not run" and all(o["execution_state"] == "Not run" for o in r["obligations"]) for r in rows), "Plan is not verification success")
check("watchdog_representable_21_bits", bounds["run_watchdog_cycles"] < 2**21, "2M tick watchdog count fits21bits")
check("stretch_timeout_representable_16_bits", bounds["scl_wait_timeout_cycles"] < 2**16, "22k tick timeout fits16bits")
check("host_timeout_width_explicit", math.ceil(math.log2(bounds["host_timeout_cycles"] + 1)) == 17, "65536 literal terminal count needs17bits;16bit overflow is an implementation alternative")
check("raw_storage_max", (bounds["image_capacity_max_bytes"] + bounds["tx_capacity_bytes"] + bounds["rx_capacity_bytes"]) * 8 == 2304, "2304raw bits excluding metadata/control/CDC/timers")
check("raw_with_host_staging_max", (bounds["image_capacity_max_bytes"] + bounds["tx_capacity_bytes"] + bounds["rx_capacity_bytes"] + 48) * 8 == 2688, "2688raw bits including24+24host staging; excludes remaining state")
check("stretch_timeout_has_margin", bounds["scl_wait_timeout_cycles"] / fmax > bounds["target_stretch_event_max_us"] / 1e6 + 5e-6, "Even fastest clock allows1ms event plus5us detection/rise allowance; actual electrical contract separate")
# workloads.md6.5:162periods at95kHz floor,1ms bus-acquisition,
#100us special/control phases and50ms allowed target-added stretching.
i2c_budget_s = 162 / 95000 + .001 + .0001 + bounds["target_stretch_aggregate_max_us"] / 1e6
check("bounded_i2c_fits_run", i2c_budget_s < bounds["run_watchdog_cycles"] / fmax, {"conservative_seconds": i2c_budget_s, "earliest_watchdog_seconds":bounds["run_watchdog_cycles"] / fmax})
# workloads.md4.3:peer1.5% slow, first start10ms, then adjacent frames.
uart_budget_s = .010 + 16 * 10 / (115200 * .985)
check("bounded_uart_fits_12ms_deadline", uart_budget_s < .012 < bounds["run_watchdog_cycles"] / fmax, {"seconds":uart_budget_s})
spi_budget_s = (16 * 8 * 1.1 + 15 * 11 + .6 + .6) * 1e-6
check("bounded_spi_fits_350us_deadline", spi_budget_s < .00035, {"seconds":spi_budget_s})
uart_phase_error = 1/16 + 9.5 * max(1.015/.995 - 1, 1.005/.985 - 1) + .04 + .04 + .02
check("uart_proposed_phase_budget", uart_phase_error < .5, {"bit_fraction":uart_phase_error,"scope":"allocated margin, not unknown receiver proof"})
spi_critical_ns = 65 + 100 + 150 + 2/fmin*1e9 + 25
check("spi_two_cycle_critical_budget", spi_critical_ns <= 450, {"nanoseconds":spi_critical_ns,"scope":"conditional Lin/Lout budgets, not achieved path"})
i2c_data_ns = 250 + 4/fmin*1e9 + 100 + 200
check("i2c_fast_data_response_budget", i2c_data_ns <= 800 < 900, {"nanoseconds":i2c_data_ns})
rp_min = (3.3*1.05-.4)/.003
rp_max = 300e-9/(.8473*100e-12)
check("i2c_pullup_window", rp_min < 2200*.95 <= 2200*1.05 < rp_max, {"min_ohm":rp_min,"max_ohm":rp_max})
rise_min_ns = .8473*2200*.95*20e-12*1e9
rise_max_ns = .8473*2200*1.05*100e-12*1e9
check("i2c_passive_rise_window", 20 <= rise_min_ns < rise_max_ns <= 200, {"min_ns":rise_min_ns,"max_ns":rise_max_ns,"scope":"ideal RC estimate, qualification still required"})

# interfaces.md: dedicated8in/8out host and8uio, fixed envelope/staging.
check("host_input_pin_budget", 4 + 1 + 1 + 1 + 1 == 8, "request nibble+valid+ready+stop+reserved")
check("host_output_pin_budget", 4 + 1 + 1 + 1 + 1 == 8, "response nibble+requestready+responsevalid+running+alert")
check("host_begin_envelope_length", sum([2,1,2,2,2,1,1,1,1]) == 13 <= 24, "architecture,format,length,entry,CRC and4policybytes")
check("host_capability_length", sum([1,1,2,1,2,1,1,1,4,4,2,4]) == 24, "DISCOVER bounded24bytepayload")
check("image_block_frame_fits", 2 + 16 <= 24 and 2 + 16 <= 24, "WRITE_IMAGE offset+16 and ARM_DATA counts+16 fit staging")
def crc16(data):
    crc = 0xffff
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ (0x1021 if crc & 0x8000 else 0)) & 0xffff
    return crc
check("crc_contract_reference_vector", crc16(b"123456789") == 0x29b1, "document algorithm matches common vector; not DUT loader tested")

for group in ["preexisting_modified_files", "preexisting_untracked_files"]:
    entries = preserved.get(group, {})
    mismatches = [name for name, expected in entries.items() if not (root/name).exists() or hashlib.sha256((root/name).read_bytes()).hexdigest() != expected]
    check(group + "_unchanged", not mismatches, {"count":len(entries), "mismatches":mismatches})
result = {"scope":"G1 document/comparison arithmetic checks only; no hardware runs or source-authentication proof", "checks":checks, "pass":all(v["pass"] for v in checks.values()), "clock_hz":{"min":fmin,"max":fmax}, "run_timeout_ms":{"min":bounds["run_watchdog_cycles"]/fmax*1000,"max":bounds["run_watchdog_cycles"]/fmin*1000}}
(here / "document-validation.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
raise SystemExit(0 if result["pass"] else 1)
