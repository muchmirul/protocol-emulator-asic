"""Independent integer-picosecond I2C threshold-trace checks; not a DUT model."""
from dataclasses import dataclass, field
from typing import Literal

PS_PER_NS = 1000

@dataclass(frozen=True)
class Crossing:
    time_ps: int
    line: Literal["scl", "sda"]
    direction: Literal["rise", "fall"]
    threshold: Literal[30, 70]

@dataclass(frozen=True)
class Trace:
    crossings: tuple[Crossing, ...]
    start_ps: int
    end_ps: int
    initial_scl: int = 1
    initial_sda: int = 1

@dataclass(frozen=True)
class Profile:
    mode: Literal["fast", "standard"] = "fast"
    # The period endpoint is explicit; do not silently substitute another.
    period_reference: Literal["F70", "F30", "R70"] = "F30"

    @property
    def limits(self):
        # All durations are integer ps except period floor division handled below.
        if self.mode == "fast":
            return dict(low=1_400_000, high=750_000, start_hold=750_000,
                        restart_setup=750_000, stop_setup=750_000, bus_free=1_500_000,
                        data_setup=200_000, data_valid=800_000, min_period=2_500_000,
                        minimum_rate_hz=380_000)
        return dict(low=4_900_000, high=4_200_000, start_hold=4_200_000,
                    restart_setup=4_900_000, stop_setup=4_200_000, bus_free=4_900_000,
                    data_setup=300_000, data_valid=3_000_000, min_period=10_000_000,
                    minimum_rate_hz=95_000)

@dataclass(frozen=True)
class Stretch:
    """Target-added hold only while the controller is released, from driver monitor."""
    start_ps: int
    end_ps: int

@dataclass(frozen=True)
class DriveSample:
    time_ps: int
    controller_pull_low: bool
    target_pull_low: bool

@dataclass(frozen=True)
class TimerWindow:
    """Optional independent monitor observations, not inferable from SCL alone."""
    kind: Literal["scl_wait", "bus_acquisition", "run"]
    start_tick: int
    end_tick: int
    result: Literal["completed", "timeout", "aborted", "pending"]

@dataclass(frozen=True)
class ExpectedSegment:
    # ACK bits are wire values: 0=ACK, 1=NACK; includes address ACK.
    values: tuple[int, ...]
    ack_bits: tuple[int, ...]

@dataclass(frozen=True)
class Edge:
    line: str
    direction: str
    start_ps: int
    end_ps: int

@dataclass(frozen=True)
class Violation:
    code: str
    time_ps: int | None
    detail: str

@dataclass
class Result:
    violations: list[Violation] = field(default_factory=list)
    not_established: list[str] = field(default_factory=list)
    coverage: dict[str, int] = field(default_factory=dict)
    segments: list[ExpectedSegment] = field(default_factory=list)

    @property
    def ok(self):
        """Only the performed checks; NOT candidate/protocol/physical acceptance."""
        return not self.violations

    def fail(self, code, time_ps, detail):
        self.violations.append(Violation(code, time_ps, detail))


def stretches_from_drivers(samples: tuple[DriveSample, ...], end_ps: int):
    """First sample supplies initial driver levels. Source must observe physical OEs.

    A target holding low concurrently with the controller is not added stretch.
    This is ownership evidence, not a measurement derivable from a wire-only trace.
    """
    if not samples or any(a.time_ps >= b.time_ps for a, b in zip(samples, samples[1:])):
        raise ValueError("driver samples need a strictly increasing initial state")
    if end_ps < samples[-1].time_ps:
        raise ValueError("end precedes driver samples")
    result = []
    start = None
    for sample in samples:
        held = sample.target_pull_low and not sample.controller_pull_low
        if held and start is None:
            start = sample.time_ps
        if not held and start is not None:
            if sample.time_ps > start:
                result.append(Stretch(start, sample.time_ps))
            start = None
    if start is not None and end_ps > start:
        result.append(Stretch(start, end_ps))
    return tuple(result)


def _edges(trace, result):
    if trace.start_ps >= trace.end_ps or trace.initial_scl not in (0, 1) or trace.initial_sda not in (0, 1):
        result.fail("TRACE_FORMAT", None, "invalid trace interval/initial levels")
        return []
    levels = {"scl": trace.initial_scl, "sda": trace.initial_sda}
    pending = {}
    edges = []
    last = trace.start_ps
    for c in trace.crossings:
        if (not isinstance(c.time_ps, int) or c.time_ps < last or c.time_ps > trace.end_ps
                or c.line not in levels or c.direction not in ("rise", "fall")
                or c.threshold not in (30, 70)):
            result.fail("TRACE_FORMAT", c.time_ps, "invalid or unsorted crossing")
            return []
        last = c.time_ps
        if c.line not in pending:
            required_direction = "rise" if levels[c.line] == 0 else "fall"
            required_threshold = 30 if c.direction == "rise" else 70
            if c.direction != required_direction or c.threshold != required_threshold:
                result.fail("TRACE_FORMAT", c.time_ps, "crossing does not start next complete transition")
                return []
            pending[c.line] = c
        else:
            begin = pending.pop(c.line)
            required_threshold = 70 if begin.direction == "rise" else 30
            if c.direction != begin.direction or c.threshold != required_threshold or c.time_ps <= begin.time_ps:
                result.fail("TRACE_FORMAT", c.time_ps, "unpaired/reversing/zero-duration transition")
                return []
            edges.append(Edge(c.line, c.direction, begin.time_ps, c.time_ps))
            levels[c.line] = int(c.direction == "rise")
    if pending:
        result.fail("TRACE_FORMAT", trace.end_ps, "incomplete threshold transition at trace end")
    return sorted(edges, key=lambda e: e.start_ps)


def _stable(line_edges, initial, at_ps):
    """Return (level, since); None level denotes the 30..70% band."""
    level, since = initial, None
    for e in line_edges:
        if e.start_ps > at_ps:
            break
        if at_ps < e.end_ps:
            return None, e.start_ps
        level, since = int(e.direction == "rise"), e.end_ps
    return level, since


def check_trace(trace: Trace, *, profile=Profile(),
                stretches: tuple[Stretch, ...] | None = None,
                timers: tuple[TimerWindow, ...] | None = None,
                expected: tuple[ExpectedSegment, ...] | None = None,
                require_terminal_stop=True) -> Result:
    """Check captured pin thresholds; no DUT instructions/state or expected-edge schedule.

    stretches=() explicitly certifies no target-added stretching in this trace.
    stretches=None leaves rate-floor/data-valid exemptions unestablished.
    expected contains transaction bytes/ACK requirements, not DUT-derived expected edges.
    """
    result = Result()
    if profile.mode not in ("fast", "standard") or profile.period_reference not in ("F70", "F30", "R70"):
        result.fail("PROFILE", None, "unsupported mode/period endpoint")
        return result
    edges = _edges(trace, result)
    if any(v.code == "TRACE_FORMAT" for v in result.violations):
        return result
    lim = profile.limits
    scl = [e for e in edges if e.line == "scl"]
    sda = [e for e in edges if e.line == "sda"]
    rises = [e for e in scl if e.direction == "rise"]
    falls = [e for e in scl if e.direction == "fall"]
    result.coverage.update(scl_rises=len(rises), scl_falls=len(falls), sda_transitions=len(sda))
    for edge in edges:
        duration = edge.end_ps - edge.start_ps
        lower, upper = (20_000, 200_000) if edge.direction == "rise" else (15_000, 150_000)
        if not lower <= duration <= upper:
            result.fail("EDGE_RATE", edge.start_ps, f"{edge.line} {edge.direction}: {duration} ps outside {lower}..{upper}")

    stretch_list = stretches or ()
    if stretches is None:
        result.not_established.append("No driver-ownership evidence: no-stretch rate floor/data-valid exemptions and stretch bounds are not established.")
    else:
        previous_end = trace.start_ps
        total = 0
        for stretch in stretch_list:
            if not trace.start_ps <= stretch.start_ps < stretch.end_ps <= trace.end_ps or stretch.start_ps < previous_end:
                result.fail("STRETCH_FORMAT", stretch.start_ps, "stretch intervals must be ordered, disjoint and within trace")
            duration = stretch.end_ps - stretch.start_ps
            if duration > 1_000_000_000:
                result.fail("STRETCH_EVENT", stretch.start_ps, f"{duration} ps exceeds 1 ms target-added stretch")
            previous_end = stretch.end_ps
            total += duration
        if total > 50_000_000_000:
            result.fail("STRETCH_TOTAL", None, f"{total} ps exceeds 50 ms aggregate")
        result.coverage["stretch_events"] = len(stretch_list)

    def stretched(a, b):
        return any(s.start_ps < b and s.end_ps > a for s in stretch_list)

    # An SDA transition wholly within stable SCL-high is a START/STOP candidate.
    # Expected transaction checks distinguish intentional protocol boundaries from wrong data changes.
    boundaries = []
    for edge in sda:
        scl_level, _ = _stable(scl, trace.initial_scl, edge.start_ps)
        overlapping_scl = any(e.start_ps < edge.end_ps and e.end_ps > edge.start_ps for e in scl)
        end_level, _ = _stable(scl, trace.initial_scl, edge.end_ps)
        if scl_level == 1 and end_level == 1 and not overlapping_scl:
            boundaries.append(("start" if edge.direction == "fall" else "stop", edge))
        elif scl_level != 0 or end_level != 0 or overlapping_scl:
            result.fail("SDA_ORDER", edge.start_ps, "SDA entered/left indeterminate range before SCL was confirmed low")

    active_start = None
    previous_stop = None
    for kind, edge in boundaries:
        if kind == "start":
            if active_start is None:
                free_since = trace.start_ps if previous_stop is None else previous_stop.end_ps
                # Initial trace levels must actually establish the observed free interval.
                high_since = _stable(scl, trace.initial_scl, edge.start_ps)[1]
                free_since = max(free_since, high_since or trace.start_ps)
                if edge.start_ps - free_since < lim["bus_free"]:
                    result.fail("BUS_FREE", edge.start_ps, "insufficient observed both-high time before START")
            else:
                last_rise = [e for e in rises if e.end_ps <= edge.start_ps]
                if not last_rise or edge.start_ps - last_rise[-1].end_ps < lim["restart_setup"]:
                    result.fail("RESTART_SETUP", edge.start_ps, "repeated START setup below limit")
            following = next((e for e in falls if e.start_ps >= edge.end_ps), None)
            if following is None or following.start_ps - edge.end_ps < lim["start_hold"]:
                result.fail("START_HOLD", edge.end_ps, "START hold to SCL falling70 below limit or absent")
            active_start = edge
        else:
            if active_start is None:
                result.fail("UNEXPECTED_STOP", edge.start_ps, "STOP outside an observed transaction")
            prior = [e for e in rises if e.end_ps <= edge.start_ps]
            if not prior or edge.start_ps - prior[-1].end_ps < lim["stop_setup"]:
                result.fail("STOP_SETUP", edge.start_ps, "STOP setup from SCL rising70 below limit")
            previous_stop = edge
            active_start = None
    if require_terminal_stop:
        if not boundaries or boundaries[-1][0] != "stop" or active_start is not None:
            result.fail("MISSING_STOP", trace.end_ps, "successful finite trace must finish with observed STOP")
        elif trace.end_ps - boundaries[-1][1].end_ps < lim["bus_free"]:
            result.fail("TERMINAL_BUS_FREE", trace.end_ps, "trace does not retain terminal bus-free interval")

    # Pulse and data checks use threshold endpoints, never output command times.
    for rise in rises:
        preceding = [e for e in falls if e.end_ps <= rise.start_ps]
        if preceding:
            low_edge = preceding[-1]
            low = rise.start_ps - low_edge.end_ps
            if low < lim["low"]:
                result.fail("LOW", rise.start_ps, f"low {low} ps below {lim['low']}")
            data_changes = [e for e in sda if low_edge.end_ps <= e.start_ps and e.end_ps <= rise.start_ps]
            if stretches is not None and not stretched(low_edge.start_ps, rise.end_ps):
                valid = data_changes[-1].end_ps if data_changes else low_edge.end_ps
                if valid - low_edge.end_ps > lim["data_valid"]:
                    result.fail("DATA_VALID", valid, "SDA data/ACK valid too late after SCL falling30")
        level, stable_since = _stable(sda, trace.initial_sda, rise.start_ps)
        stable_since = trace.start_ps if stable_since is None else stable_since
        if level is None or rise.start_ps - stable_since < lim["data_setup"]:
            result.fail("DATA_SETUP", rise.start_ps, "SDA not stable by required interval before SCL rising30")
        following = next((e for e in falls if e.start_ps >= rise.end_ps), None)
        if following and following.start_ps - rise.end_ps < lim["high"]:
            result.fail("HIGH", following.start_ps, "SCL high below selected minimum")

    period_edges = rises if profile.period_reference == "R70" else falls
    point = (lambda e: e.start_ps) if profile.period_reference == "F70" else (lambda e: e.end_ps)
    checked_periods = 0
    for left, right in zip(period_edges, period_edges[1:]):
        a, b = point(left), point(right)
        if any(a <= edge.start_ps <= b for _, edge in boundaries):
            continue  # Initial START, repeated START and STOP phases are not data-clock periods.
        duration = b - a
        checked_periods += 1
        if duration < lim["min_period"]:
            result.fail("PERIOD_MIN", b, f"{profile.period_reference} period {duration} ps is too short")
        if stretches is not None and not stretched(a, b) and duration * lim["minimum_rate_hz"] > 10**12:
            result.fail("PERIOD_MAX", b, f"{profile.period_reference} no-stretch period {duration} ps is too long")
    result.coverage["periods_checked"] = checked_periods

    # Decode complete clocks only. The special-phase SCL rise before STOP/reSTART
    # is not a data clock unless it also has a completed following falling edge.
    for i, (kind, start) in enumerate(boundaries):
        if kind != "start":
            continue
        end = boundaries[i + 1][1].start_ps if i + 1 < len(boundaries) else trace.end_ps
        bit_values = []
        for rise in rises:
            if not start.end_ps <= rise.end_ps < end:
                continue
            complete_fall = next((f for f in falls if rise.end_ps < f.start_ps < end), None)
            if complete_fall is None:
                continue
            bit, _ = _stable(sda, trace.initial_sda, rise.end_ps)
            if bit is None:
                result.fail("SAMPLE_INDETERMINATE", rise.end_ps, "SDA is not stable at SCL rising70")
            else:
                bit_values.append(bit)
        if len(bit_values) % 9:
            result.fail("PARTIAL_BYTE", end, f"{len(bit_values)} completed clocks not a multiple of nine")
        values, acks = [], []
        for offset in range(0, len(bit_values) - 8, 9):
            value = 0
            for bit in bit_values[offset:offset + 8]:
                value = (value << 1) | bit
            values.append(value)
            acks.append(bit_values[offset + 8])
        if not values:
            result.fail("EMPTY_SEGMENT", end, "START segment contains no complete address")
        result.segments.append(ExpectedSegment(tuple(values), tuple(acks)))
    _check_transaction_shape(result)
    if expected is None:
        result.not_established.append("Expected bytes/ACK decisions absent: observed decode is not a data-correctness result.")
    elif tuple(result.segments) != expected:
        result.fail("TRANSACTION_DATA", None, f"observed {result.segments!r}; expected {expected!r}")
    _check_timers(timers, result)
    result.not_established.append("Threshold traces do not qualify analog pads, hysteresis, unpowered loading, metastability, or spike-filter rejection; no independent-delay envelope pass is implied.")
    return result


def _check_transaction_shape(result):
    segments = result.segments
    if len(segments) > 2:
        result.fail("TRANSACTION_SHAPE", None, "baseline permits at most W followed by repeated-START R")
    if sum(max(0, len(segment.values) - 1) for segment in segments) > 16:
        result.fail("TRANSFER_SIZE", None, "combined data count exceeds 16")
    for index, segment in enumerate(segments):
        if not segment.values:
            continue
        address = segment.values[0] >> 1
        read = segment.values[0] & 1
        data_count = len(segment.values) - 1
        if not 0x08 <= address <= 0x77:
            result.fail("RESERVED_ADDRESS", None, f"address {address:#x} outside selected envelope")
        if len(segments) == 2 and ((index == 0 and read) or (index == 1 and not read)):
            result.fail("TRANSACTION_SHAPE", None, "combined baseline requires W then R")
        if len(segments) == 2 and index == 1 and address != segments[0].values[0] >> 1:
            result.fail("TRANSACTION_SHAPE", None, "combined transaction must address the same selected target")
        if segment.ack_bits[0] == 1:
            if data_count or index != len(segments) - 1:
                result.fail("NACK_TERMINATION", None, "address NACK must terminate with STOP")
            continue
        if data_count == 0:
            result.fail("TRANSFER_SIZE", None, "ACKed phase requires at least one data byte")
        elif read:
            if segment.ack_bits[1:] != (0,) * (data_count - 1) + (1,):
                result.fail("READ_FINAL_NACK", None, "controller must ACK intermediate reads and NACK last")
        elif 1 in segment.ack_bits[1:]:
            first_nack = segment.ack_bits.index(1)
            if first_nack != len(segment.ack_bits) - 1 or index != len(segments) - 1:
                result.fail("NACK_TERMINATION", None, "write NACK must terminate with STOP")


def _check_timers(timers, result):
    if timers is None:
        result.not_established.append("RUN/wait timeout tick observations absent; timeout/STOP/reset priority is not inferred from pins.")
        return
    limits = {"scl_wait": 22_000, "bus_acquisition": 22_000, "run": 2_000_000}
    for window in timers:
        if window.kind not in limits or window.result not in ("completed", "timeout", "aborted", "pending"):
            result.fail("TIMER_FORMAT", None, "unknown timer kind/result")
            continue
        elapsed = window.end_tick - window.start_tick
        limit = limits[window.kind]
        if elapsed < 0:
            result.fail("TIMER_FORMAT", None, "negative tick interval")
        elif window.result == "timeout" and elapsed != limit:
            result.fail("TIMEOUT_EDGE", None, f"{window.kind}: timeout at {elapsed}, expected {limit}")
        elif window.result in ("completed", "pending") and elapsed >= limit:
            result.fail("TIMEOUT_PRIORITY", None, f"{window.kind}: {window.result} at/after expiry {limit}")
        elif window.result == "aborted" and elapsed > limit:
            result.fail("TIMEOUT_EDGE", None, f"{window.kind}: late abort after unreported expiry")
    result.coverage["timer_windows"] = len(timers)
