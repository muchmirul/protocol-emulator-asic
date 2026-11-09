#!/usr/bin/env python3
"""Synthetic finite checker sensitivity only. No DUT, HDL, assembly, or native runs."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("check_common", HERE / "check_common.py")
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)
SCHEMA = json.loads((HERE / "trace-schema-common-expanded.json").read_text())
TESTDATA = HERE / "synthetic-output"

# Independently source-derived from immutable A77-99/207-215 and C101-103/235-258/393-427.
# Literal test tables, not calls to the checker raw-fire predicate or a captured trace.
BRANCH_TABLES = {
    "A32": dict(first=21, last=30, wait_pc=8, successor_pc=12,
                raw_fire="0000000001", next_request=31, next_action=37),
    "C128": dict(first=57, last=66, wait_pc=32, successor_pc=48,
                 raw_fire="1111111111", next_request=67, next_action=85),
}


def values(**fields):
    result = {key: "0" * width for key, width in SCHEMA["widths"].items()}
    result.update({key: cc.binary(value, SCHEMA["widths"][key]) for key, value in fields.items()})
    return result


def put(target, **fields):
    target.update({key: cc.binary(value, SCHEMA["widths"][key]) for key, value in fields.items()})


def action_witness(manual):
    """Small fabricated action pairs, deliberately not a contiguous execution trace."""
    exp, ticks = manual["expected"], {}
    shift, nbit = 0, 0
    variant = exp["F_after_CMP"]
    for index, action in enumerate(exp["actions"]):
        row, tick = action["row"], action["tick"]
        pre = values(held_valid=1, fire=1, pc=action["pc"])
        post = values(held_valid=0, pc=exp["actions"][index + 1]["pc"] if index + 1 < len(exp["actions"]) else action["pc"])
        if row == 0:
            put(post, gate_wait_limit=1000)
        if row == 1:
            put(post, L=1800, limit_valid=1)
        if row == 4:
            put(post, cmask=4, cvalue=4)
        if row == 5:
            put(pre, cmask=4, cvalue=4, observed=variant << 2)
            put(post, flag=variant)
        if row == 6:
            put(pre, flag=variant)
            put(post, flag=variant)
        if row == 7:
            put(post, pin_value=1, pin_oe=1)
        if row == 8:
            put(post, E=tick)
        if row == 9:
            put(post, shift_valid=1, collect=1)
        if row == 10:
            put(post, loop0=8)
        if row == 11:
            put(pre, shift=shift, shift_valid=1, nbit=nbit, collect=1, observed=variant << 2)
            shift, nbit = (shift << 1 | variant) & 255, nbit + 1
            put(post, shift=shift, nbit=nbit, collect=1)
        if row == 12:
            put(pre, loop0=9 - nbit)
            put(post, loop0=8 - nbit)
        if row == 13:
            put(pre, shift=exp["rx_byte"], shift_valid=1, nbit=8, collect=1)
            put(post, rx_pending=1, rx_snapshot=exp["rx_byte"], collect=1)
        if row == 14:
            put(pre, rx_count=1)
            put(post, rx_count=1)
        ticks[tick] = dict(pre=pre, post=post)
    branch = "A32" if manual["record_bytes"] == 4 else "C128"
    table = BRANCH_TABLES[branch]
    for tick in range(table["first"], table["last"]):
        ticks[tick] = dict(pre=values(fire=int(table["raw_fire"][tick - table["first"]]),
                                    pc=table["wait_pc"], held_valid=1),
                           post=values(pc=table["wait_pc"], held_valid=1))
    ticks[exp["rx_commit_tick"]] = dict(pre=values(rx_pending=1, rx_snapshot=exp["rx_byte"]), post=values(rx_count=1))
    return dict(sorted(ticks.items()))


def wait_witness(manual):
    branch = "A32" if manual["record_bytes"] == 4 else "C128"
    table = BRANCH_TABLES[branch]
    first = table["first"]
    seen = [0, 0, 0, 1, 1, 0, 0, 1, 1, 1]
    count = [0, 0, 0, 0, 1, 0, 0, 0, 1, 2]
    stamps = [0, 0, 0, first + 3, first + 3, first + 3, first + 3, first + 7, first + 7, first + 7]
    ticks = {}
    for offset in range(10):
        tick = first + offset
        ticks[tick] = dict(
            pre=values(running=1, run_ticks=tick - 1, now22=tick,
                       held_valid=1, row=int(cc.WORDS[branch][2], 16), pc=table["wait_pc"],
                       E=stamps[offset - 1] if offset else 0, L=1800, limit_valid=1,
                       wait_seen=seen[offset - 1] if offset else 0,
                       wait_count=count[offset - 1] if offset else 0, observed=seen[offset] << 1,
                       fire=int(table["raw_fire"][offset])),
            post=values(pc=table["wait_pc"] if offset < 9 else table["successor_pc"],
                        E=stamps[offset], L=1800, limit_valid=1, wait_seen=seen[offset],
                        wait_count=count[offset], held_valid=int(offset != 9)))
    return ticks


def fetch_witness(manual):
    actions = manual["expected"]["actions"]
    ticks = {tick: dict(pre=values(), post=values()) for tick in range(1, actions[-1]["tick"] + 1)}
    for index, action in enumerate(actions):
        request = 1 if index == 0 else actions[index - 1]["tick"] + 1
        pc = action["pc"]
        final_fill = request + manual["record_bytes"] + 1
        for tick in range(request, action["tick"] + 1):
            put(ticks[tick]["pre"], pc=pc, held_valid=int(tick > final_fill))
            successor = actions[index + 1]["pc"] if tick == action["tick"] and index + 1 < len(actions) else pc
            put(ticks[tick]["post"], pc=successor, held_valid=int(final_fill <= tick < action["tick"]))
        put(ticks[request]["pre"], fetch_request=1, fetch_address=pc)
        for lane in range(manual["record_bytes"]):
            byte = manual["image"][pc + lane]
            put(ticks[request + lane + 1]["post"], fetch_read=1, fetch_read_address=pc + lane,
                fetch_response_valid=1, fetch_response_lane=lane, fetch_response_data=byte)
            put(ticks[request + lane + 2]["pre"], fetch_response_valid=1, fetch_response_lane=lane, fetch_response_data=byte)
            put(ticks[request + lane + 2]["post"], fetch_assembled=lane + 1)
        put(ticks[request + manual["record_bytes"] + 1]["post"], held_valid=1)
    return ticks


def loader_witness(manual):
    start = 6 + len(manual["image"])
    terminal, edges = start + manual["fixture"]["run_edges"], []
    for edge_id in range(1, terminal + 21):
        pre = values(clear=int(edge_id <= 2), begin_load=int(edge_id == 3),
                     image_we=int(4 <= edge_id < 4 + len(manual["image"])),
                     seal=int(edge_id == 4 + len(manual["image"])),
                     arm=int(edge_id == 5 + len(manual["image"])), start=int(edge_id == start),
                     rx_re=int(terminal + 5 <= edge_id <= terminal + 20))
        post = values()
        if pre["image_we"] == "1":
            put(pre, image_address=edge_id - 4, image_data=manual["image"][edge_id - 4])
        if pre["arm"] == "1":
            put(pre, arm_rx_capacity=2)
        if pre["start"] == "1":
            put(pre, initial_oe=1, drive_allow=1)
            put(post, running=1, pin_oe=1)
        if pre["rx_re"] == "1":
            address = edge_id - terminal - 5
            put(pre, rx_read_address=address)
            put(post, rx_read_valid=int(address == 0), rx_read_data=manual["expected"]["rx_byte"] if address == 0 else 0)
        edges.append(dict(kind="edge", seq=edge_id - 1, edge_id=edge_id,
                          time_ps=25001 + (edge_id - 1) * 50000, pre=pre, post=post))
    manifest = dict(capture=dict(edge_count=terminal + 20, terminal_tail_edges=4, first_time_ps=25001,
                                last_time_ps=25001 + (terminal + 19) * 50000))
    return edges, manifest, start


def execution_witness(manual):
    """Fabricated finite landmark pairs; not an HDL or instruction interpreter."""
    exp, record_bytes = manual["expected"], manual["record_bytes"]
    branch = "A32" if record_bytes == 4 else "C128"
    fetch = fetch_witness(manual)
    wait = wait_witness(manual)
    actions = {action["tick"]: action for action in exp["actions"]}
    requests = {1 if index == 0 else exp["actions"][index - 1]["tick"] + 1: action
                for index, action in enumerate(exp["actions"])}
    state, edges = values(running=1, pin_oe=1), []
    held, target = False, exp["actions"][0]
    shift_index = 0
    for tick in range(1, exp["terminal"]["tick"] + 1):
        if tick in requests:
            target, held = requests[tick], False
        pre = state.copy()
        fire = int(tick in actions)
        if tick in wait:
            fire = int(BRANCH_TABLES[branch]["raw_fire"][tick - BRANCH_TABLES[branch]["first"]])
        put(pre, running=1, run_ticks=tick - 1, now22=tick, pc=target["pc"], held_valid=int(held),
            fire=fire, global_veto=int(tick == exp["terminal"]["tick"]))
        for field in ("fetch_request", "fetch_address"):
            pre[field] = fetch[tick]["pre"][field]
        if tick in wait:
            for field in ("wait_seen", "wait_count", "observed"):
                pre[field] = wait[tick]["pre"][field]
        post = pre.copy()
        put(post, run_ticks=tick)
        for field in ("fetch_read", "fetch_read_address", "fetch_response_valid"):
            post[field] = fetch[tick]["post"][field]
        if post["fetch_response_valid"] == "1":
            for field in ("fetch_response_lane", "fetch_response_data"):
                post[field] = fetch[tick]["post"][field]
        if tick in requests:
            put(post, fetch_assembled=0)
        if fetch[tick]["post"]["fetch_assembled"] != "00000":
            post["fetch_assembled"] = fetch[tick]["post"]["fetch_assembled"]
        if fetch[tick]["post"]["held_valid"] == "1":
            held = True
            put(post, row=int(cc.WORDS[branch][target["row"]], 16))
        if tick in wait:
            for field in ("E", "wait_seen", "wait_count"):
                post[field] = wait[tick]["post"][field]
        if tick in actions:
            put(post, wait_seen=0, wait_count=0)
            row = actions[tick]["row"]
            if row == 0:
                put(post, gate_wait_limit=1000)
            if row == 1:
                put(post, L=1800, limit_valid=1)
            if row == 3:
                put(post, limit_valid=0)
            if row == 4:
                put(post, cmask=4, cvalue=4)
            if row == 5:
                put(pre, observed=exp["F_after_CMP"] << 2)
                put(post, flag=exp["F_after_CMP"])
            if row == 7:
                put(post, pin_value=1)
            if row == 8:
                put(post, E=tick)
            if row == 9:
                put(post, shift=0, shift_valid=1, nbit=0, collect=1)
            if row == 10:
                put(post, loop0=8)
            if row == 11:
                put(pre, observed=exp["F_after_CMP"] << 2)
                shift_index += 1
                put(post, shift=((1 << shift_index) - 1) * exp["F_after_CMP"], nbit=shift_index)
            if row == 12:
                put(post, loop0=8 - shift_index)
            if row == 13:
                put(post, rx_pending=1, rx_snapshot=exp["rx_byte"])
            if row == 14:
                put(post, shift_valid=0, nbit=0, collect=0)
            if row == 15:
                put(post, E=tick, running=0, done=1, reason=2, pin_value=0, pin_oe=0,
                    fire=0, global_veto=0)
            held = False
            next_actions = [item for item in exp["actions"] if item["tick"] > tick]
            if next_actions:
                put(post, pc=next_actions[0]["pc"])
        if tick == exp["rx_commit_tick"]:
            put(post, rx_pending=0, rx_count=1, collect=0)
        put(post, held_valid=int(held))
        edges.append(dict(kind="edge", seq=tick - 1, edge_id=tick,
                          time_ps=25001 + (tick - 1) * 50000, pre=pre, post=post))
        state = post.copy()
    for tail in range(1, 21):
        tick = exp["terminal"]["tick"] + tail
        edges.append(dict(kind="edge", seq=tick - 1, edge_id=tick,
                          time_ps=25001 + (tick - 1) * 50000, pre=state.copy(), post=state.copy()))
    return edges


class CommonCheckerTests(unittest.TestCase):
    def setUp(self):
        TESTDATA.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="synthetic-", dir=TESTDATA)
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.manual = cc.manual_authority("A32", 1)

    def assertClean(self, checks):
        self.assertEqual(checks.errors, [])

    def test_four_manual_sources_and_cases(self):
        for name in cc.CASE_HASHES:
            checks = cc.Checks()
            cc.load_case(HERE / "common/cases" / name, checks)
            self.assertClean(checks)

    def test_action_positive_both_branches_variants(self):
        for branch in ("A32", "C128"):
            for variant in (0, 1):
                manual = cc.manual_authority(branch, variant)
                checks = cc.Checks()
                cc.check_actions(action_witness(manual), manual, checks)
                self.assertClean(checks)

    def test_wrong_old_shift_source_is_rejected(self):
        ticks = action_witness(self.manual)
        put(ticks[self.manual["expected"]["shift_ticks"][1]]["pre"], shift=0)
        checks = cc.Checks()
        cc.check_actions(ticks, self.manual, checks)
        self.assertTrue(any("OLD source word shift" in error for error in checks.errors))

    def test_old_observed_not_new_or_other_input(self):
        ticks = action_witness(self.manual)
        put(ticks[self.manual["expected"]["shift_ticks"][0]]["pre"], observed=2)
        checks = cc.Checks()
        cc.check_actions(ticks, self.manual, checks)
        self.assertTrue(any("SHIFT source=OLD Observed[2]" in error for error in checks.errors))

    def test_rx_snapshot_not_reread_and_drop_prefix(self):
        ticks = action_witness(self.manual)
        put(ticks[self.manual["expected"]["rx_commit_tick"]]["pre"], rx_snapshot=0)
        put(ticks[self.manual["expected"]["actions"][-2]["tick"]]["post"], rx_count=0)
        checks = cc.Checks()
        cc.check_actions(ticks, self.manual, checks)
        self.assertTrue(any("OLD RX write slot rx_snapshot" in error for error in checks.errors))
        self.assertTrue(any("DROP cannot erase committed prefix rx_count" in error for error in checks.errors))

    def test_wait_positive_and_retry_stamp_sensitivity(self):
        for branch in ("A32", "C128"):
            manual = cc.manual_authority(branch, 1)
            ticks = wait_witness(manual)
            checks = cc.Checks()
            cc.check_wait(ticks, manual, checks)
            self.assertClean(checks)
            put(ticks[manual["expected"]["wait_complete_tick"]]["post"], E=manual["expected"]["wait_complete_tick"])
            checks = cc.Checks()
            cc.check_wait(ticks, manual, checks)
            self.assertTrue(any("WAIT first-match/retry stamp E" in error for error in checks.errors))

    def test_fetch_rplus2_and_manual_response_byte(self):
        for branch in ("A32", "C128"):
            manual = cc.manual_authority(branch, 0)
            ticks = fetch_witness(manual)
            checks = cc.Checks()
            cc.check_fetch(ticks, manual, checks)
            self.assertClean(checks)
            put(ticks[3]["pre"], fetch_response_data=255)
            checks = cc.Checks()
            cc.check_fetch(ticks, manual, checks)
            self.assertTrue(any("OLD native byte response fetch_response_data" in error for error in checks.errors))

    def test_execution_rejects_unsolicited_pins_and_invalid_timer_data(self):
        edges = execution_witness(self.manual)
        put(edges[9]["pre"], pin_value=1)
        put(edges[9]["post"], pin_value=1)
        put(edges[39]["post"], L=0, D=5, due_valid=1)
        checks = cc.Checks()
        cc.check_execution(edges, self.manual, checks)
        self.assertTrue(any("fixed input-prefix output state pin_value" in error for error in checks.errors))
        for field in ("L", "D", "due_valid"):
            self.assertTrue(any("fixed input-prefix timer state " + field in error for error in checks.errors))

    def test_fetch_pc_and_held_glitches_rejected_between_retirements(self):
        ticks = fetch_witness(self.manual)
        checks = cc.Checks()
        cc.check_fetch(ticks, self.manual, checks)
        self.assertClean(checks)
        put(ticks[9]["pre"], pc=8)
        put(ticks[24]["pre"], held_valid=0)
        put(ticks[10]["post"], held_valid=1)
        checks = cc.Checks()
        cc.check_fetch(ticks, self.manual, checks)
        self.assertTrue(any("finite OLD PC/held lifetime pc" in error for error in checks.errors))
        self.assertTrue(any("finite OLD PC/held lifetime held_valid" in error for error in checks.errors))
        self.assertTrue(any("finite held fill/retirement lifetime held_valid" in error for error in checks.errors))

    def test_loader_window_positive_and_truncated_tail(self):
        edges, manifest, _ = loader_witness(self.manual)
        checks = cc.Checks()
        cc.check_loader_window(edges, manifest, self.manual, checks)
        self.assertClean(checks)
        checks = cc.Checks()
        cc.check_loader_window(edges[:-1], manifest, self.manual, checks)
        self.assertTrue(any("truncated tail" in error for error in checks.errors))
        bad = copy.deepcopy(edges)
        put(bad[-1]["pre"], rx_read_address=0)
        checks = cc.Checks()
        cc.check_loader_window(bad, manifest, self.manual, checks)
        self.assertTrue(any("complete RX prefix read rx_read_address" in error for error in checks.errors))

    def test_exact_peer_oe_and_old_raw_observation(self):
        edges, _, start = loader_witness(self.manual)
        for edge in edges:
            tick = edge["edge_id"] - start
            peer = 4
            for event in self.manual["fixture"]["peer_events"]:
                if tick > event["after_run_tick"]:
                    peer = event["peer_value"]
            for side in ("pre", "post"):
                put(edge[side], peer_value=peer, peer_oe=6)
                edge[side]["raw"] = cc.resolved_bits(*(edge[side][field] for field in ("pin_value", "pin_oe", "peer_value", "peer_oe")))
            edge["post"]["observed"] = edge["pre"]["raw"]
        checks = cc.Checks()
        cc.check_pins(edges, [], self.manual, start, checks)
        self.assertClean(checks)
        put(edges[start + 23]["pre"], peer_oe=0)
        checks = cc.Checks()
        cc.check_pins(edges, [], self.manual, start, checks)
        self.assertTrue(any("exact public peer schedule peer_oe" in error for error in checks.errors))
        self.assertEqual(cc.resolved_bits("0", "1", "1", "1"), "x")
        self.assertEqual(cc.resolved_bits("x", "0", "0", "0"), "1")

    def test_execution_finite_positive_and_terminal_write_veto(self):
        for branch in ("A32", "C128"):
            for variant in (0, 1):
                manual = cc.manual_authority(branch, variant)
                edges = execution_witness(manual)
                checks = cc.Checks()
                cc.check_execution(edges, manual, checks)
                self.assertClean(checks)
                put(edges[-1]["post"], shift=23, rx_count=2)
                checks = cc.Checks()
                cc.check_execution(edges, manual, checks)
                self.assertTrue(any("terminal tail ordinary write veto: shift" in error for error in checks.errors))
                self.assertTrue(any("terminal tail latch/output/prefix hold rx_count" in error for error in checks.errors))

    def clean_execution(self, branch, variant):
        manual = cc.manual_authority(branch, variant)
        edges = execution_witness(manual)
        checks = cc.Checks()
        cc.check_execution(edges, manual, checks)
        self.assertClean(checks)
        return manual, edges

    def assertSemanticError(self, checks, predicate):
        self.assertTrue(any(predicate in error for error in checks.errors), checks.errors)

    def test_literal_branch_tables_and_four_contiguous_positives(self):
        for branch, table in BRANCH_TABLES.items():
            for variant in (0, 1):
                with self.subTest(branch=branch, variant=variant):
                    manual, edges = self.clean_execution(branch, variant)
                    self.assertEqual(manual["expected"]["wait_earliest_action_tick"], table["first"])
                    self.assertEqual(manual["expected"]["wait_complete_tick"], table["last"])
                    self.assertEqual("".join(edge["pre"]["fire"] for edge in edges[table["first"] - 1:table["last"]]),
                                     table["raw_fire"])
                    self.assertEqual(cc.number(edges[table["last"] - 1]["post"]["pc"]), table["successor_pc"])
                    self.assertEqual(edges[table["next_request"] - 1]["pre"]["fetch_request"], "1")
                    self.assertEqual(edges[table["next_action"] - 1]["pre"]["fire"], "1")
                    pin = dict(kind="pin", seq=len(edges), time_ps=edges[-1]["time_ps"],
                               **{field: edges[-1]["post"][field] for field in cc._helpers.PIN_FIELDS})
                    checks = cc.Checks()
                    cc.envelope(edges + [pin], SCHEMA, checks)
                    self.assertClean(checks)

    def test_each_WAIT_edge_branch_native_raw_fire(self):
        for branch, table in BRANCH_TABLES.items():
            for variant in (0, 1):
                for tick in range(table["first"], table["last"] + 1):
                    with self.subTest(branch=branch, variant=variant, tick=tick):
                        manual, edges = self.clean_execution(branch, variant)
                        edges[tick - 1]["pre"]["fire"] = "0" if table["raw_fire"][tick - table["first"]] == "1" else "1"
                        checks = cc.Checks()
                        cc.check_execution(edges, manual, checks)
                        self.assertSemanticError(checks, "WAIT branch-native raw fire")
                        self.assertSemanticError(checks, "finite branch-native raw fire predicate")

    def test_fetch_final_fill_ordinary_END_and_unknown_raw_fire(self):
        for branch, table in BRANCH_TABLES.items():
            for variant in (0, 1):
                manual = cc.manual_authority(branch, variant)
                mutations = [(1, "1"), (manual["record_bytes"] + 2, "1"),
                             (manual["expected"]["actions"][0]["tick"], "0"),
                             (manual["expected"]["terminal"]["tick"], "0"),
                             (table["first"], "x"), (table["last"], "z")]
                for tick, value in mutations:
                    with self.subTest(branch=branch, variant=variant, tick=tick, value=value):
                        manual, edges = self.clean_execution(branch, variant)
                        edges[tick - 1]["pre"]["fire"] = value
                        checks = cc.Checks()
                        cc.check_execution(edges, manual, checks)
                        self.assertSemanticError(checks, "finite branch-native raw fire predicate")

    def test_each_OLD_WAIT_eligibility_witness_remains_required(self):
        mutations = dict(running=0, held_valid=0, row=0, pc=1, run_ticks=0, now22=1,
                         static_illegal=1, static_bounds=1, D=1, due_valid=1,
                         L=1801, limit_valid=0, stop=1, clear=1, reject_now=1,
                         reject_reason=19, global_veto=1)
        for branch, table in BRANCH_TABLES.items():
            for variant in (0, 1):
                manual = cc.manual_authority(branch, variant)
                for field, value in mutations.items():
                    with self.subTest(branch=branch, variant=variant, field=field):
                        ticks = wait_witness(manual)
                        clean = cc.Checks()
                        cc.check_wait(ticks, manual, clean)
                        self.assertClean(clean)
                        put(ticks[table["first"]]["pre"], **{field: value})
                        checks = cc.Checks()
                        cc.check_wait(ticks, manual, checks)
                        self.assertSemanticError(checks, "WAIT OLD eligibility witnesses " + field)
                ticks = wait_witness(manual)
                del ticks[table["first"] + 4]
                checks = cc.Checks()
                cc.check_wait(ticks, manual, checks)
                self.assertSemanticError(checks, "missing finite WAIT resident edge")

    def test_WAIT_sample_false_retry_count_E_L_mutations(self):
        for branch, table in BRANCH_TABLES.items():
            for variant in (0, 1):
                mutations = [(3, "pre", "observed", 0, "WAIT consumes OLD input pin1"),
                             (0, "post", "wait_seen", 1, "WAIT local continuous interval wait_seen"),
                             (3, "post", "wait_count", 1, "WAIT local continuous interval wait_count"),
                             (5, "post", "wait_seen", 1, "WAIT local continuous interval wait_seen"),
                             (5, "post", "wait_count", 1, "WAIT local continuous interval wait_count"),
                             (6, "pre", "wait_seen", 1, "WAIT OLD retry/count/limit wait_seen"),
                             (6, "pre", "wait_count", 1, "WAIT OLD retry/count/limit wait_count"),
                             (7, "post", "E", table["first"] + 3, "WAIT first-match/retry stamp E"),
                             (9, "post", "E", table["last"], "WAIT first-match/retry stamp E"),
                             (2, "post", "E", table["first"] + 2, "WAIT first-match/retry stamp E"),
                             (5, "post", "L", 1801, "WAIT first-match/retry stamp L"),
                             (5, "post", "limit_valid", 0, "WAIT first-match/retry stamp limit_valid"),
                             (8, "pre", "E", table["first"] + 3, "WAIT OLD retry/count/limit E")]
                for offset, side, field, value, predicate in mutations:
                    with self.subTest(branch=branch, variant=variant, offset=offset, side=side, field=field):
                        manual, edges = self.clean_execution(branch, variant)
                        put(edges[table["first"] + offset - 1][side], **{field: value})
                        checks = cc.Checks()
                        cc.check_execution(edges, manual, checks)
                        self.assertSemanticError(checks, predicate)

    def test_WAIT_early_stuck_wrong_and_missing_retirement_consequences(self):
        for branch, table in BRANCH_TABLES.items():
            for variant in (0, 1):
                mutations = [(offset, field, value) for offset in (0, 3, 4, 5, 7, 8)
                             for field, value in (("held_valid", 0), ("pc", table["successor_pc"]))]
                mutations += [(9, "held_valid", 1), (9, "pc", table["wait_pc"]), (9, "pc", 0)]
                for offset, field, value in mutations:
                    with self.subTest(branch=branch, variant=variant, offset=offset, field=field, value=value):
                        manual, edges = self.clean_execution(branch, variant)
                        put(edges[table["first"] + offset - 1]["post"], **{field: value})
                        checks = cc.Checks()
                        cc.check_execution(edges, manual, checks)
                        self.assertSemanticError(checks, "WAIT finite committed residency/successor " + field)
                        self.assertSemanticError(checks, "finite held fill/retirement lifetime " + field)
                manual, edges = self.clean_execution(branch, variant)
                del edges[table["first"] + 3]
                checks = cc.Checks()
                cc.check_execution(edges, manual, checks)
                self.assertSemanticError(checks, "fixed complete RUN window")
                self.assertSemanticError(checks, "missing finite WAIT resident edge")
                manual, edges = self.clean_execution(branch, variant)
                put(edges[table["first"] - 1]["pre"], pc=table["wait_pc"] + 1)
                checks = cc.Checks()
                cc.check_execution(edges, manual, checks)
                self.assertSemanticError(checks, "actual native byte PC alignment/extent")

    def test_next_fetch_and_manual_response_mutations(self):
        for branch, table in BRANCH_TABLES.items():
            for variant in (0, 1):
                for tick, field, value in ((table["last"], "fetch_request", 1),
                                           (table["next_request"], "fetch_request", 0),
                                           (table["next_request"] + 1, "fetch_request", 1),
                                           (table["next_request"], "fetch_address", table["successor_pc"] + 1)):
                    with self.subTest(branch=branch, variant=variant, tick=tick, field=field):
                        manual, edges = self.clean_execution(branch, variant)
                        put(edges[tick - 1]["pre"], **{field: value})
                        checks = cc.Checks()
                        cc.check_execution(edges, manual, checks)
                        self.assertSemanticError(checks, "finite request schedule/byte PC")
                for tick, side, field, value, predicate in (
                        (2, "post", "fetch_response_lane", 1, "registered native byte read fetch_response_lane"),
                        (3, "pre", "fetch_response_valid", 0, "OLD native byte response fetch_response_valid"),
                        (3, "pre", "fetch_response_data", 255, "OLD native byte response fetch_response_data"),
                        (3, "post", "fetch_assembled", 2, "R+2 OLD response assembly fetch_assembled")):
                    manual, edges = self.clean_execution(branch, variant)
                    put(edges[tick - 1][side], **{field: value})
                    checks = cc.Checks()
                    cc.check_execution(edges, manual, checks)
                    self.assertSemanticError(checks, predicate)

    def test_END_separate_veto_and_terminal_consequences(self):
        mutations = [("pre", "global_veto", 0, "END native action and terminal veto global_veto"),
                     ("post", "held_valid", 1, "END cancels held record without ordinary successor held_valid"),
                     ("post", "pc", 0, "END cancels held record without ordinary successor pc"),
                     ("post", "pin_oe", 1, "END02 terminal/STAMP pin_oe"),
                     ("post", "done", 0, "END02 terminal/STAMP done"),
                     ("post", "rx_pending", 1, "terminal cancels all pending valid state rx_pending"),
                     ("post", "fetch_busy", 1, "terminal cancels all pending valid state fetch_busy")]
        for branch in BRANCH_TABLES:
            for variant in (0, 1):
                for side, field, value, predicate in mutations:
                    manual, edges = self.clean_execution(branch, variant)
                    terminal = manual["expected"]["terminal"]["tick"]
                    self.assertEqual(edges[terminal - 1]["pre"]["fire"], "1")
                    self.assertEqual(edges[terminal - 1]["pre"]["global_veto"], "1")
                    put(edges[terminal - 1][side], **{field: value})
                    checks = cc.Checks()
                    cc.check_execution(edges, manual, checks)
                    self.assertSemanticError(checks, predicate)
                manual, edges = self.clean_execution(branch, variant)
                put(edges[-1]["post"], shift=23)
                checks = cc.Checks()
                cc.check_execution(edges, manual, checks)
                self.assertSemanticError(checks, "terminal tail ordinary write veto: shift")

    def test_nonterminal_veto_and_unsolicited_write_mutations(self):
        for branch in BRANCH_TABLES:
            for variant in (0, 1):
                mutations = [("pre", field, 1, "no unexpected terminal safety condition " + field)
                             for field in ("stop", "clear", "reject_now")]
                mutations += [("pre", "global_veto", 1, "ordinary RUN not vetoed global_veto"),
                              ("post", "shift", 1, "ordinary/automatic write forbidden: shift"),
                              ("post", "loop1", 1, "no automatic TX/unused loop write loop1"),
                              ("post", "consumed_tx", 1, "no automatic TX/unused loop write consumed_tx"),
                              ("post", "rx_count", 1, "RX prefix only snapshot/commit+1 rx_count")]
                for side, field, value, predicate in mutations:
                    manual, edges = self.clean_execution(branch, variant)
                    put(edges[0][side], **{field: value})
                    checks = cc.Checks()
                    cc.check_execution(edges, manual, checks)
                    self.assertSemanticError(checks, predicate)

    def test_four_case_identity_fixture_and_program_mutations(self):
        for name in cc.CASE_HASHES:
            original_path = HERE / "common/cases" / name
            original = json.loads(original_path.read_text())
            case_path = self.directory / "cases" / name
            case_path.parent.mkdir(parents=True, exist_ok=True)
            program_path = (case_path.parent / original["program"]).resolve()
            program_path.parent.mkdir(parents=True, exist_ok=True)
            program_path.write_bytes((original_path.parent / original["program"]).read_bytes())
            case_path.write_bytes(original_path.read_bytes())
            checks = cc.Checks()
            cc.load_case(case_path, checks)
            self.assertClean(checks)
            for key, value, predicate in (("branch", "wrong", "case identity"),
                                           ("fixture", {}, "case exact public fixture"),
                                           ("expected", {}, "case finite manual landmarks"),
                                           ("manual_record_words_hex", [], "case manual field words")):
                changed = copy.deepcopy(original)
                changed[key] = value
                case_path.write_text(json.dumps(changed))
                checks = cc.Checks()
                cc.load_case(case_path, checks)
                self.assertSemanticError(checks, predicate)
            case_path.write_bytes(original_path.read_bytes())
            program = json.loads(program_path.read_text())
            program["rows"][0]["gate_wait_limit"] = 999
            program_path.write_text(json.dumps(program))
            checks = cc.Checks()
            cc.load_case(case_path, checks)
            self.assertSemanticError(checks, "frozen public program source")
            self.assertSemanticError(checks, "exact public source operands")

    def test_public_VCD_raw_join_clock_and_unknown_to_zero_mutations(self):
        mapping = {field: "tb." + field for field in cc._helpers.PUBLIC_VCD}
        codes = {field: chr(33 + index) for index, field in enumerate(mapping)}
        lines = ["$timescale 1ps $end", "$scope module tb $end"]
        for field, code in codes.items():
            lines.append("$var wire %d %s %s $end" % (1 if field == "clk" else SCHEMA["widths"][field], code, field))
        lines += ["$upscope $end", "$enddefinitions $end", "#0"]
        lines += ["b0 " + code for code in codes.values()]
        lines += ["#25000", "1" + codes["clk"], "#25001"]
        path = self.directory / "raw-public.vcd"
        path.write_text("\n".join(lines) + "\n")
        edge = dict(time_ps=25001, pre=values(), post=values())
        pin = dict(kind="pin", seq=0, time_ps=0, **{field: edge["post"][field] for field in cc._helpers.PIN_FIELDS})
        clean = cc.Checks()
        cc.check_vcd(path, mapping, [edge], [pin], SCHEMA, clean)
        self.assertClean(clean)
        for side in ("pre", "post"):
            changed = copy.deepcopy(edge)
            put(changed[side], raw=1)
            checks = cc.Checks()
            cc.check_vcd(path, mapping, [changed], [pin], SCHEMA, checks)
            self.assertSemanticError(checks, "VCD/" + ("preedge" if side == "pre" else "postedge") + " public join raw")
        changed = dict(edge, time_ps=25002)
        checks = cc.Checks()
        cc.check_vcd(path, mapping, [changed], [pin], SCHEMA, checks)
        self.assertSemanticError(checks, "native clock/settled timestamp join")
        unknown_lines = ["bx " + codes["raw"] if line == "b0 " + codes["raw"] else line for line in lines]
        path.write_text("\n".join(unknown_lines) + "\n")
        checks = cc.Checks()
        cc.check_vcd(path, mapping, [edge], [pin], SCHEMA, checks)
        self.assertSemanticError(checks, "VCD/preedge public join raw")
        self.assertSemanticError(checks, "VCD/postedge public join raw")

    def test_new_OLD_sample_side_and_RX_commit_sensitivities(self):
        for branch, table in BRANCH_TABLES.items():
            for variant in (0, 1):
                manual, edges = self.clean_execution(branch, variant)
                edge = edges[table["first"] + 3 - 1]
                put(edge["pre"], observed=0, raw=0)
                put(edge["post"], observed=2, raw=2)
                checks = cc.Checks()
                cc.check_execution(edges, manual, checks)
                self.assertSemanticError(checks, "WAIT consumes OLD input pin1")
                for side, field, value, predicate in (
                        ("pre", "rx_pending", 0, "OLD RX write slot rx_pending"),
                        ("pre", "rx_snapshot", 1 - variant, "OLD RX write slot rx_snapshot"),
                        ("post", "collect", 1, "RX commit+1 clears collect collect"),
                        ("post", "rx_count", 0, "RX commit+1 clears collect rx_count")):
                    manual, edges = self.clean_execution(branch, variant)
                    tick = manual["expected"]["rx_commit_tick"]
                    self.assertEqual(edges[tick - 1]["pre"]["fire"], "0")
                    put(edges[tick - 1][side], **{field: value})
                    checks = cc.Checks()
                    cc.check_execution(edges, manual, checks)
                    self.assertSemanticError(checks, predicate)

    def test_END_fetch_tail_E_and_ordinary_retirement_order_mutations(self):
        for branch in BRANCH_TABLES:
            for variant in (0, 1):
                manual, edges = self.clean_execution(branch, variant)
                terminal = manual["expected"]["terminal"]["tick"]
                put(edges[terminal - 1]["post"], E=terminal - 1)
                checks = cc.Checks()
                cc.check_execution(edges, manual, checks)
                self.assertSemanticError(checks, "END02 terminal/STAMP E")
                manual, edges = self.clean_execution(branch, variant)
                first_action = manual["expected"]["actions"][0]
                put(edges[first_action["tick"] - 1]["post"], held_valid=1)
                checks = cc.Checks()
                cc.check_execution(edges, manual, checks)
                self.assertSemanticError(checks, "finite committed ordinary retirement ticks/PC/successor order")
                manual, edges = self.clean_execution(branch, variant)
                put(edges[manual["expected"]["terminal"]["tick"]]["pre"], fetch_request=1)
                checks = cc.Checks()
                cc.check_execution(edges, manual, checks)
                self.assertSemanticError(checks, "terminal tail no successor fetch fetch_request")

    def test_complete_continuity_width_and_missing_edge_mutations(self):
        manual, edges = self.clean_execution("A32", 0)
        pin = dict(kind="pin", seq=len(edges), time_ps=edges[-1]["time_ps"],
                   **{field: edges[-1]["post"][field] for field in cc._helpers.PIN_FIELDS})
        checks = cc.Checks()
        cc.envelope(edges + [pin], SCHEMA, checks)
        self.assertClean(checks)
        changed = copy.deepcopy(edges)
        changed[8]["pre"]["shift"] = "x" * 8
        checks = cc.Checks()
        cc.envelope(changed + [pin], SCHEMA, checks)
        self.assertSemanticError(checks, "pre/post continuity shift")
        changed = copy.deepcopy(edges)
        del changed[20]["pre"]["fire"]
        checks = cc.Checks()
        cc.envelope(changed + [pin], SCHEMA, checks)
        self.assertSemanticError(checks, "four-state width fire")
        changed = copy.deepcopy(edges)
        changed[20]["pre"]["fire"] = "00"
        checks = cc.Checks()
        cc.envelope(changed + [pin], SCHEMA, checks)
        self.assertSemanticError(checks, "four-state width fire")
        changed = copy.deepcopy(edges)
        del changed[24]
        checks = cc.Checks()
        cc.envelope(changed + [pin], SCHEMA, checks)
        self.assertSemanticError(checks, "paired edge sequence")
        self.assertSemanticError(checks, "clock period")

    def test_unknown_is_not_zero_and_four_state_is_retained(self):
        self.assertIsNone(cc.number("xxxxxxxx"))
        pre, post = values(running=1), values()
        pre["run_ticks"] = "x" * 21
        checks = cc.Checks()
        cc.run_edges([dict(pre=pre, post=post)], checks)
        self.assertTrue(any("unknown RUN elapsed" in error for error in checks.errors))
        pre, post = values(), values()
        pre["shift"], post["shift"] = "x" * 8, "x" * 8
        record = dict(kind="edge", seq=0, edge_id=1, time_ps=25001, pre=pre, post=post)
        pin = {field: post[field] for field in cc._helpers.PIN_FIELDS}
        pin.update(kind="pin", seq=1, time_ps=25001)
        checks = cc.Checks()
        cc.envelope([record, pin], SCHEMA, checks)
        self.assertClean(checks)
        del pre["rx_snapshot"]
        checks = cc.Checks()
        cc.envelope([record, pin], SCHEMA, checks)
        self.assertTrue(any("four-state width rx_snapshot" in error for error in checks.errors))

    def test_wrong_image_and_metadata_source_sha(self):
        manual = self.manual
        paths = {role: self.directory / role for role in ("image_bin", "image_hex", "image_rows", "image_metadata", "program")}
        paths["program"].write_bytes((HERE / "common/programs/a32-input-prefix.json").read_bytes())
        paths["image_bin"].write_bytes(manual["image"])
        paths["image_hex"].write_text("\n".join(format(byte, "02x") for byte in manual["image"]))
        paths["image_rows"].write_text("\n".join(cc.WORDS["A32"]))
        metadata = dict(source_sha256=cc.digest(paths["program"]), image_sha256=cc.hashlib.sha256(manual["image"]).hexdigest(),
                        capacity_bytes=128, row_count=16, image_bytes=64,
                        rows=[dict(index=index, byte_offset=index * 4, word=int(word, 16)) for index, word in enumerate(cc.WORDS["A32"])])
        paths["image_metadata"].write_text(json.dumps(metadata))
        checks = cc.Checks()
        cc.check_images(paths, "A32", manual, checks)
        self.assertClean(checks)
        paths["image_bin"].write_bytes(bytes([manual["image"][0] ^ 1]) + manual["image"][1:])
        metadata["source_sha256"] = "0" * 64
        paths["image_metadata"].write_text(json.dumps(metadata))
        checks = cc.Checks()
        cc.check_images(paths, "A32", manual, checks)
        self.assertTrue(any("binary image differs" in error for error in checks.errors))
        self.assertTrue(any("metadata source SHA" in error for error in checks.errors))

    def test_vcd_missing_callback_rejected(self):
        mapping = {field: "tb." + field for field in cc._helpers.PUBLIC_VCD}
        codes = {field: chr(33 + index) for index, field in enumerate(mapping)}
        lines = ["$timescale 1ps $end", "$scope module tb $end"]
        for field, code in codes.items():
            lines.append("$var wire %d %s %s $end" % (1 if field == "clk" else SCHEMA["widths"][field], code, field))
        lines += ["$upscope $end", "$enddefinitions $end", "#0"]
        lines += ["b0 " + code for code in codes.values()]
        lines += ["#25000", "1" + codes["clk"], "#25001"]
        path = self.directory / "public.vcd"
        path.write_text("\n".join(lines) + "\n")
        edge = dict(time_ps=25001, pre=values(), post=values())
        pin = dict(kind="pin", seq=0, time_ps=0, **{field: edge["post"][field] for field in cc._helpers.PIN_FIELDS})
        checks = cc.Checks()
        cc.check_vcd(path, mapping, [edge], [pin], SCHEMA, checks)
        self.assertClean(checks)
        checks = cc.Checks()
        cc.check_vcd(path, mapping, [edge], [], SCHEMA, checks)
        self.assertTrue(any("missing immediate callback" in error for error in checks.errors))

    def test_manifest_provenance_and_time_sensitivity(self):
        case_path = HERE / "common/cases/a32-input-prefix-1.json"
        case = json.loads(case_path.read_text())
        program = (case_path.parent / case["program"]).resolve()
        def bound(path, **extra):
            return dict(path=str(path), sha256=cc.digest(path), **extra)
        for name, data in dict(log="synthetic-only", tools=json.dumps(dict(tools=["synthetic"], environment_limits=["not native"])),
                               profile=json.dumps(dict(resolved_semantics=dict(C_origin0="Earliest missed event"),
                                    required_common_assumptions=dict(watchdog_actual_limit_ticks=2000000))),
                               cost=json.dumps(dict(categories={key:dict(scope="synthetic") for key in cc._helpers.CATEGORIES},
                                    whole_system_unknowns={key:None for key in cc._helpers.UNKNOWN_COSTS}, mapped_area_claim=False))).items():
            (self.directory / name).write_text(data)
        log = self.directory / "log"
        sources = [bound(HERE / "check_common.py", role="checker"), bound(HERE / "test_check_common.py"),
                   bound(cc.HELPER_PATH), bound(case_path), bound(program), bound(HERE.parent / "trace-schema.json"),
                   bound(HERE / "trace-schema-common-expanded.json")]
        sources += [bound(log, role=role) for role in ("candidate", "testbench", "fetch", "payload", "pin_policy")]
        artifacts = {role:bound(log) for role in ("image_bin", "image_hex", "image_rows", "image_metadata", "trace", "vcd", "native_log", "compile_log")}
        artifacts.update(program=bound(program), config=bound(case_path), expectations=bound(case_path),
                         schema=bound(HERE.parent / "trace-schema.json"), profile=bound(self.directory / "profile"),
                         cost=bound(self.directory / "cost"), tool_identity=bound(self.directory / "tools"))
        command = dict(command="synthetic unit-test placeholder; never executed", exit_code=0,
                       started_utc="2026-11-04T00:00:01Z", finished_utc="2026-11-04T00:00:02Z",
                       stdout_log=bound(log), stderr_log=bound(log))
        manifest = dict(schema="g201-ac-execution-attempt-v1", case=case["case_id"], branch="A32", native_exit_code=0,
                        frozen_utc="2026-11-04T00:00:00Z", commands=[command] * 3, sources=sources, artifacts=artifacts,
                        vcd_signals={field:"tb." + field for field in cc._helpers.PUBLIC_VCD})
        manifest_path = self.directory / "manifest.json"
        manifest_path.write_text(json.dumps(manifest))
        checks = cc.Checks()
        cc.validate_manifest(manifest_path, case_path, checks)
        self.assertClean(checks)
        expanded = copy.deepcopy(manifest)
        expanded["artifacts"]["schema"] = bound(HERE / "trace-schema-common-expanded.json")
        manifest_path.write_text(json.dumps(expanded))
        checks = cc.Checks()
        cc.validate_manifest(manifest_path, case_path, checks, schema_path=HERE / "trace-schema-common-expanded.json")
        self.assertClean(checks)
        for omitted_path in (HERE / "test_check_common.py", HERE / "trace-schema-common-expanded.json"):
            changed = copy.deepcopy(expanded)
            changed["sources"] = [source for source in changed["sources"] if source["path"] != str(omitted_path)]
            manifest_path.write_text(json.dumps(changed))
            checks = cc.Checks()
            cc.validate_manifest(manifest_path, case_path, checks, schema_path=HERE / "trace-schema-common-expanded.json")
            self.assertSemanticError(checks, "source freeze omits authority/helper/checker/tests: " + omitted_path.name)
        stale_schema = copy.deepcopy(expanded)
        stale_schema["artifacts"]["schema"]["sha256"] = "0" * 64
        manifest_path.write_text(json.dumps(stale_schema))
        checks = cc.Checks()
        cc.validate_manifest(manifest_path, case_path, checks, schema_path=HERE / "trace-schema-common-expanded.json")
        self.assertSemanticError(checks, "artifact schema: sha256 mismatch")
        altered_schema = copy.deepcopy(SCHEMA)
        altered_schema["continuity"].append("gate_wait_limit")
        schema_path = self.directory / "bad-schema.json"
        schema_path.write_text(json.dumps(altered_schema))
        altered_manifest = copy.deepcopy(expanded)
        altered_manifest["artifacts"]["schema"] = bound(schema_path)
        altered_manifest["sources"].append(bound(schema_path))
        manifest_path.write_text(json.dumps(altered_manifest))
        checks = cc.Checks()
        cc.validate_manifest(manifest_path, case_path, checks, schema_path=schema_path)
        self.assertTrue(any("duplicate schema continuity field" in error for error in checks.errors))
        bad = copy.deepcopy(manifest)
        bad["commands"][0]["started_utc"] = "2026-11-03T23:59:59Z"
        bad["sources"][0]["sha256"] = "0" * 64
        manifest_path.write_text(json.dumps(bad))
        checks = cc.Checks()
        cc.validate_manifest(manifest_path, case_path, checks)
        self.assertTrue(any("predates unique freeze" in error for error in checks.errors))
        self.assertTrue(any("frozen active checker binding" in error for error in checks.errors))


class CompletionPremiseTests(unittest.TestCase):
    def test_only_first_preclear_running_may_be_unknown(self):
        manual = cc.manual_authority("A32", 0)
        edges, manifest, _ = loader_witness(manual)
        edges[0]["pre"]["running"] = "x"
        good = cc.Checks()
        cc.check_loader_window(edges, manifest, manual, good)
        self.assertEqual(good.errors, [])
        for index, value in ((0,"1"),(0,"z"),(1,"x"),(1,"1"),(2,"x"),(2,"1"),(len(edges)-1,"x"),(len(edges)-1,"1")):
            changed = copy.deepcopy(edges)
            changed[index]["pre"]["running"] = value
            bad = cc.Checks()
            cc.check_loader_window(changed, manifest, manual, bad)
            self.assertTrue(any("no hidden RUN" in error for error in bad.errors))
        changed = copy.deepcopy(edges)
        changed[0]["post"]["running"] = "x"
        bad = cc.Checks()
        cc.check_loader_window(changed, manifest, manual, bad)
        self.assertTrue(any("synchronous clear POST" in error for error in bad.errors))

    def test_delta_callbacks_retained_but_only_final_tuple_resolves(self):
        manual = cc.manual_authority("A32", 0)
        transient = dict(time_ps=0, pin_value="00000000", pin_oe="00000001",
                         peer_value="00000000", peer_oe="00000000", raw="11111111")
        settled = dict(transient, raw="11111110")
        callbacks = [transient, settled]
        good = cc.Checks()
        cc.check_pins([], callbacks, manual, 0, good)
        self.assertEqual(good.errors, [])
        self.assertEqual(callbacks, [transient, settled])
        self.assertEqual(cc.final_callbacks(callbacks), [settled])
        bad = cc.Checks()
        cc.check_pins([], [settled, transient], manual, 0, bad)
        self.assertTrue(bad.errors)


if __name__ == "__main__":
    unittest.main(verbosity=2)
