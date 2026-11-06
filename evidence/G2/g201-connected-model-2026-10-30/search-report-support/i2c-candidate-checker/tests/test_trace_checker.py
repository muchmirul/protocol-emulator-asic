import sys
import unittest
from dataclasses import replace
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source"))
from i2c_trace_checker import (Crossing, Trace, Profile, Stretch, DriveSample,
                               TimerWindow, ExpectedSegment, check_trace,
                               stretches_from_drivers)

NS = 1000

class SyntheticWire:
    """Checker-only hand-authored waveform generator. Never used as a candidate."""
    def __init__(self, mode="fast"):
        self.events = []
        self.sda = 1
        self.mode = mode
        self.period = 2600 if mode == "fast" else 10300
        self.release = 1600 if mode == "fast" else 5600
        self.special = 800 if mode == "fast" else 5000
        self.first = 2000 if mode == "fast" else 5000
        self.expected = []

    def edge(self, line, direction, start_ns, duration_ns=None):
        duration_ns = duration_ns or (100 if direction == "rise" else 25)
        a, b = (30, 70) if direction == "rise" else (70, 30)
        self.events.extend([Crossing(start_ns * NS, line, direction, a),
                            Crossing((start_ns + duration_ns) * NS, line, direction, b)])

    def data(self, value, at_ns):
        if value != self.sda:
            self.edge("sda", "rise" if value else "fall", at_ns)
            self.sda = value

    def transaction(self, segments):
        # Each segment is explicitly supplied bytes plus wire ACK bits.
        start = self.first
        self.data(0, start)
        falling = start + 25 + self.special
        self.edge("scl", "fall", falling)
        for index, segment in enumerate(segments):
            self.expected.append(segment)
            bits = []
            for value, ack in zip(segment.values, segment.ack_bits):
                bits += [(value >> n) & 1 for n in range(7, -1, -1)] + [ack]
            for bit in bits:
                self.data(bit, falling + 100)
                self.edge("scl", "rise", falling + self.release)
                falling += self.period
                self.edge("scl", "fall", falling)
            if index + 1 < len(segments):
                self.data(1, falling + 100)
                self.edge("scl", "rise", falling + self.release)
                restart = falling + self.release + 100 + self.special
                self.data(0, restart)
                falling = restart + 25 + self.special
                self.edge("scl", "fall", falling)
            else:
                self.data(0, falling + 100)
                self.edge("scl", "rise", falling + self.release)
                stop = falling + self.release + 100 + self.special
                self.data(1, stop)
        end = stop + 100 + (1600 if self.mode == "fast" else 5000)
        return Trace(tuple(sorted(self.events, key=lambda c: c.time_ps)), 0, end * NS)


def run_valid(mode="fast", segments=None):
    segments = segments or (ExpectedSegment((0x24, 0xA5), (0, 0)),)
    synth = SyntheticWire(mode)
    trace = synth.transaction(segments)
    return trace, tuple(synth.expected)


def shift_after(trace, at_ps, delta_ps):
    events = tuple(replace(c, time_ps=c.time_ps + (delta_ps if c.time_ps >= at_ps else 0)) for c in trace.crossings)
    return replace(trace, crossings=tuple(sorted(events, key=lambda c: c.time_ps)), end_ps=trace.end_ps + delta_ps)


def codes(result):
    return {v.code for v in result.violations}


class ThresholdCheckerTests(unittest.TestCase):
    def check(self, trace, expected=None, **kwargs):
        return check_trace(trace, expected=expected, stretches=(), **kwargs)

    def test_valid_write_both_modes_and_all_period_endpoints(self):
        for mode in ("fast", "standard"):
            trace, expected = run_valid(mode)
            for endpoint in ("F70", "F30", "R70"):
                result = self.check(trace, expected, profile=Profile(mode, endpoint))
                self.assertTrue(result.ok, result.violations)
                self.assertGreater(result.coverage["periods_checked"], 0)
                self.assertEqual(result.segments, list(expected))

    def test_combined_and_last_read_nack(self):
        segments = (ExpectedSegment((0x24, 0x3C), (0, 0)), ExpectedSegment((0x25, 0xA5, 0x5A), (0, 0, 1)))
        trace, expected = run_valid(segments=segments)
        result = self.check(trace, expected)
        self.assertTrue(result.ok, result.violations)
        wrong = (segments[0], replace(segments[1], ack_bits=(0, 0, 0)))
        self.assertIn("TRANSACTION_DATA", codes(self.check(trace, wrong)))

    def test_acked_final_read_is_rejected_even_if_expected_agrees(self):
        segment = ExpectedSegment((0x25, 0xA5), (0, 0))
        trace, expected = run_valid(segments=(segment,))
        self.assertIn("READ_FINAL_NACK", codes(self.check(trace, expected)))

    def test_address_nack_and_write_data_nack_stop(self):
        for segment in (ExpectedSegment((0x24,), (1,)), ExpectedSegment((0x24, 0xA5), (0, 1))):
            trace, expected = run_valid(segments=(segment,))
            result = self.check(trace, expected)
            self.assertTrue(result.ok, result.violations)
        trace, expected = run_valid(segments=(ExpectedSegment((0x24, 0xA5, 0x55), (0, 1, 0)),))
        self.assertIn("NACK_TERMINATION", codes(self.check(trace, expected)))

    def test_reserved_and_oversize_are_not_approved_by_expectations(self):
        trace, expected = run_valid(segments=(ExpectedSegment((0x02, 0x01), (0, 0)),))
        self.assertIn("RESERVED_ADDRESS", codes(self.check(trace, expected)))
        segment = ExpectedSegment((0x24,) + tuple(range(17)), (0,) * 18)
        trace, expected = run_valid(segments=(segment,))
        self.assertIn("TRANSFER_SIZE", codes(self.check(trace, expected)))

    def test_restart_setup_and_terminal_free_are_checked(self):
        segments = (ExpectedSegment((0x24, 0x3C), (0, 0)), ExpectedSegment((0x25, 0xA5), (0, 1)))
        trace, expected = run_valid(segments=segments)
        # Find the repeated START by locating SDA falling70 while SCL was last rising70.
        scl_level = 1
        restart = None
        starts = 0
        for c in trace.crossings:
            if c.line == "scl":
                if c.threshold == 70 and c.direction == "rise":
                    scl_level = 1
                elif c.threshold == 30 and c.direction == "fall":
                    scl_level = 0
            elif c.direction == "fall" and c.threshold == 70 and scl_level:
                starts += 1
                if starts == 2:
                    restart = c
                    break
        self.assertIsNotNone(restart)
        moved = tuple(replace(c, time_ps=c.time_ps - 200 * NS)
                      if c.line == "sda" and restart.time_ps <= c.time_ps <= restart.time_ps + 25 * NS else c
                      for c in trace.crossings)
        bad = replace(trace, crossings=tuple(sorted(moved, key=lambda c: c.time_ps)))
        self.assertIn("RESTART_SETUP", codes(self.check(bad, expected)))
        self.assertIn("TERMINAL_BUS_FREE", codes(self.check(replace(trace, end_ps=trace.end_ps - 300 * NS), expected)))

    def test_full_16_data_byte_write(self):
        segment = ExpectedSegment((0x24,) + tuple(range(16)), (0,) * 17)
        trace, expected = run_valid(segments=(segment,))
        result = self.check(trace, expected)
        self.assertTrue(result.ok, result.violations)
        self.assertEqual(len(result.segments[0].values), 17)

    def test_period_too_slow_is_rejected_not_relabelled_stretch(self):
        trace, expected = run_valid()
        falls = [c for c in trace.crossings if c.line == "scl" and c.direction == "fall" and c.threshold == 70]
        bad = shift_after(trace, falls[3].time_ps, 200 * NS)
        self.assertIn("PERIOD_MAX", codes(self.check(bad, expected)))
        unknown = check_trace(bad, expected=expected)
        self.assertNotIn("PERIOD_MAX", codes(unknown))
        self.assertTrue(any("ownership" in item for item in unknown.not_established))

    def test_period_too_fast_and_high_too_short(self):
        trace, expected = run_valid()
        falls = [c for c in trace.crossings if c.line == "scl" and c.direction == "fall" and c.threshold == 70]
        bad = shift_after(trace, falls[3].time_ps, -200 * NS)
        self.assertTrue({"PERIOD_MIN", "HIGH"}.issubset(codes(self.check(bad, expected))))

    def test_low_duration_and_setup_reject(self):
        trace, expected = run_valid()
        rises = [c for c in trace.crossings if c.line == "scl" and c.direction == "rise" and c.threshold == 30]
        chosen = rises[1].time_ps
        moved = tuple(replace(c, time_ps=c.time_ps - 250 * NS) if c.line == "scl" and chosen <= c.time_ps <= chosen + 100 * NS else c for c in trace.crossings)
        bad = replace(trace, crossings=tuple(sorted(moved, key=lambda c: c.time_ps)))
        self.assertIn("LOW", codes(self.check(bad, expected)))
        # Move an existing data transition close to its following rising30.
        data = next(c for c in trace.crossings if c.line == "sda" and c.time_ps > 3000 * NS)
        end = next(c for c in trace.crossings if c.line == "sda" and c.time_ps > data.time_ps)
        rise = next(c for c in rises if c.time_ps > end.time_ps)
        delta = rise.time_ps - 50 * NS - end.time_ps
        moved = tuple(replace(c, time_ps=c.time_ps + delta) if c is data or c is end else c for c in trace.crossings)
        bad = replace(trace, crossings=tuple(sorted(moved, key=lambda c: c.time_ps)))
        self.assertIn("DATA_SETUP", codes(self.check(bad, expected)))
        self.assertIn("DATA_VALID", codes(self.check(bad, expected)))

    def test_sda_order_before_scl_falling30(self):
        trace, expected = run_valid()
        data = next(c for c in trace.crossings if c.line == "sda" and c.time_ps > 3000 * NS)
        end = next(c for c in trace.crossings if c.line == "sda" and c.time_ps > data.time_ps)
        fall = max(c.time_ps for c in trace.crossings if c.line == "scl" and c.direction == "fall" and c.threshold == 70 and c.time_ps < data.time_ps)
        delta = fall + 10 * NS - data.time_ps
        moved = tuple(replace(c, time_ps=c.time_ps + delta) if c is data or c is end else c for c in trace.crossings)
        bad = replace(trace, crossings=tuple(sorted(moved, key=lambda c: c.time_ps)))
        self.assertIn("SDA_ORDER", codes(self.check(bad, expected)))

    def test_start_hold_busfree_and_stop_setup(self):
        trace, expected = run_valid()
        # Put the trace origin close to first START without moving its waveform.
        self.assertIn("BUS_FREE", codes(self.check(replace(trace, start_ps=1000 * NS), expected)))
        first_fall = next(c.time_ps for c in trace.crossings if c.line == "scl" and c.direction == "fall")
        self.assertIn("START_HOLD", codes(self.check(shift_after(trace, first_fall, -200 * NS), expected)))
        sda = [c for c in trace.crossings if c.line == "sda"]
        final = sda[-2:]
        moved = tuple(replace(c, time_ps=c.time_ps - 200 * NS) if c in final else c for c in trace.crossings)
        bad = replace(trace, crossings=tuple(sorted(moved, key=lambda c: c.time_ps)))
        self.assertIn("STOP_SETUP", codes(self.check(bad, expected)))

    def test_malformed_trace_and_edge_rate(self):
        trace, expected = run_valid()
        self.assertIn("TRACE_FORMAT", codes(self.check(replace(trace, crossings=trace.crossings[1:]), expected)))
        c = trace.crossings[1]
        moved = (trace.crossings[0], replace(c, time_ps=trace.crossings[0].time_ps + 5 * NS)) + trace.crossings[2:]
        self.assertIn("EDGE_RATE", codes(self.check(replace(trace, crossings=moved), expected)))

    def test_explicit_stretch_exempts_only_intersecting_period(self):
        trace, expected = run_valid()
        rises = [c for c in trace.crossings if c.line == "scl" and c.direction == "rise" and c.threshold == 30]
        at = rises[2].time_ps
        delayed = shift_after(trace, at, 100_000 * NS)
        result = check_trace(delayed, expected=expected, stretches=(Stretch(at, at + 100_000 * NS),))
        self.assertTrue(result.ok, result.violations)
        self.assertIn("PERIOD_MAX", codes(self.check(delayed, expected)))

    def test_driver_stretch_measurement_excludes_controller_low(self):
        monitor = (DriveSample(0, True, True), DriveSample(100, False, True),
                   DriveSample(300, False, False), DriveSample(500, True, True),
                   DriveSample(700, False, False))
        self.assertEqual(stretches_from_drivers(monitor, 1000), (Stretch(100, 300),))

    def test_stretch_per_event_and_aggregate(self):
        trace = Trace((), 0, 70_000_000_000)
        over = check_trace(trace, stretches=(Stretch(1, 1_000_000_002),), require_terminal_stop=False)
        self.assertIn("STRETCH_EVENT", codes(over))
        spans = tuple(Stretch(i * 1_100_000_000, i * 1_100_000_000 + 1_000_000_000) for i in range(51))
        over = check_trace(trace, stretches=spans, require_terminal_stop=False)
        self.assertIn("STRETCH_TOTAL", codes(over))

    def test_timeout_exact_edges_and_timeout_wins(self):
        trace, expected = run_valid()
        windows = (TimerWindow("scl_wait", 15, 22014, "completed"),
                   TimerWindow("scl_wait", 15, 22015, "timeout"),
                   TimerWindow("run", 0, 2_000_000, "timeout"))
        self.assertTrue(self.check(trace, expected, timers=windows).ok)
        for window in (TimerWindow("scl_wait", 0, 22000, "completed"),
                       TimerWindow("run", 0, 2_000_000, "pending")):
            self.assertIn("TIMEOUT_PRIORITY", codes(self.check(trace, expected, timers=(window,))))
        self.assertIn("TIMEOUT_EDGE", codes(self.check(trace, expected, timers=(TimerWindow("scl_wait", 0, 22001, "timeout"),))))

    def test_threshold_endpoint_counterexample_not_hidden(self):
        trace, expected = run_valid()
        # At 2600 ns F70 spacing, one fall expands25->150 ns. F30 then
        # increases to2725 ns; the following F30 period contracts to2475 ns.
        ends = [c for c in trace.crossings if c.line == "scl" and c.direction == "fall" and c.threshold == 30]
        selected = ends[3]
        # No SDA change in that low interval avoids creating a separate ordering fault.
        moved = tuple(replace(c, time_ps=c.time_ps + 125 * NS) if c is selected else c for c in trace.crossings)
        bad = replace(trace, crossings=tuple(sorted(moved, key=lambda c: c.time_ps)))
        result = self.check(bad, expected, profile=Profile(period_reference="F30"))
        self.assertTrue({"PERIOD_MAX", "PERIOD_MIN"}.issubset(codes(result)))
        f70 = self.check(bad, expected, profile=Profile(period_reference="F70"))
        self.assertNotIn("PERIOD_MAX", codes(f70))
        self.assertNotIn("PERIOD_MIN", codes(f70))

if __name__ == "__main__":
    unittest.main(verbosity=2)
