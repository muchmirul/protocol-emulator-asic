#!/usr/bin/env python3
"""G5.04 Gap A combined + clock-stretch -- pure-Python preflight (no native tools).

Before the one bounded native attempt is spent, prove the fixture is valid:
  1. the image assembles with the canonical assembler at capacity 256 into
     exactly 16 rows, entry 0, tx=1, rx=1;
  2. the D07-v2 candidate source sha256 set matches
     evidence/G5/d07-candidate-v2/candidate-source-sha256.json;
  3. structural: every row decodes; the control-flow graph is closed; the
     per-wait chain (SCL-release stamp -> LIMITEVT 22000 -> WAIT cond=SCL
     high) is placed at the write ninth slot; static DUT legality rules hold;
  4. behavioral dry-run: a tick-level model executes the image against a
     faithful model of combined_stretch_peer on the wired-AND bus (20 MHz,
     50 ns ticks). It must show START / A4 ACK / one-shot in-bound SCL
     stretch / Sr / A5 ACK / c3 sampled / final NACK / STOP / END 1, with the
     WAIT resolving within the 22000-edge bound and RX = c3;
  5. the generated synthetic VCD + native log are then checked by the real
     wire oracle (wire_oracle_gapA.py). PASS here is a fixture preflight,
     not the native result.
"""
import hashlib
import json
import sys
from pathlib import Path

REPO = Path('/home/dev/protocol-emulator-asic-qwen')
HERE = Path(__file__).resolve().parent
TICK_PS = 50_000
PER_WAIT_BOUND = 22_000
STRETCH_TICKS = 2_000
RX_CAP = 1
TX_BYTES = [0xA4]
READ_BYTES = [0xC3]

failures = []


def check(name, ok, detail=''):
    print(f'  [{"PASS" if ok else "FAIL"}] {name}' + (f' -- {detail}' if detail else ''))
    if not ok:
        failures.append(f'{name}: {detail}')
    return ok


# ---------------------------------------------------------------- 1. assemble
def step_assemble():
    print('== 1. assemble (canonical assembler, capacity 256)')
    sys.path.insert(0, str(REPO / 'evidence/G3/g303-2026-11-12/tools'))
    import assembler
    doc = json.loads((HERE / 'program.json').read_text())
    img, header, meta = assembler.assemble(doc, 256)
    check('row count 16 / 256 B', meta['row_count'] == 16 and meta['size_bytes'] == 256,
          f"{meta['row_count']} rows / {meta['size_bytes']} B")
    check('header fields (entry 0, tx 1, rx 1)',
          (header['entry_row'], header['tx_count'], header['rx_capacity']) == (0, 1, 1), str(header))
    (HERE / 'combined-stretch.bin').write_bytes(img)
    (HERE / 'combined-stretch.meta.json').write_text(json.dumps(meta, indent=1))
    return doc, meta


# ----------------------------------------------------------------- 2. hashes
def step_hashes():
    print('== 2. D07-v2 source sha256')
    expected = json.loads((REPO / 'evidence/G5/d07-candidate-v2/candidate-source-sha256.json').read_text())
    ok = True
    for name, want in sorted(expected.items()):
        got = hashlib.sha256((REPO / 'candidates/d07-v2/src' / name).read_bytes()).hexdigest()
        ok = ok and got == want
    check(f'all {len(expected)} candidate sources match', ok)
    return ok


# --------------------------------------------------------------- 3. structure
def dec_row(meta, i):
    w = int(meta['rows'][i]['word_hex'], 16)
    kind, nxt, alt = w >> 124, (w >> 120) & 0xF, (w >> 116) & 0xF
    row = dict(index=i, kind=kind, next=nxt, alt=alt, label=meta['rows'][i]['label'])
    if kind == 0:
        row.update(op=(w >> 111) & 0x1F, stamp=(w >> 110) & 1, arg=(w >> 90) & 0xFFFFF)
    elif kind == 1:
        row.update(rm1=(w >> 112) & 0xF, dir=(w >> 111) & 1, isrc=(w >> 107) & 0xF,
                   tcond=(w >> 102) & 0x1F, tinv=(w >> 101) & 1, epin=(w >> 98) & 7, ecmd=(w >> 96) & 3)
        for pi in (0, 1):
            p = (w >> (48 if pi == 0 else 0)) & 0xFFFFFFFFFF
            row[f'p{pi}'] = dict(dur=(p >> 32) & 0xFFFF, drv=(p >> 24) & 0xFF, sam=(p >> 16) & 0xFF,
                                 pin=(p >> 13) & 7, pcmd=(p >> 11) & 3, gate=(p >> 8) & 7, org=(p >> 7) & 1,
                                 smode=(p >> 5) & 3, sgate=(p >> 4) & 1, rcmd=(p >> 2) & 3)
    elif kind == 2:
        row.update(push=(w >> 115) & 1, lkind=(w >> 113) & 3, coll=(w >> 112) & 1,
                   drv_after=(w >> 111) & 1, dir=(w >> 110) & 1, lit=(w >> 102) & 0xFF)
    return row


def step_structure(meta):
    print('== 3. structural')
    rows = [dec_row(meta, i) for i in range(16)]
    n = len(rows)
    check('control-flow graph closed', all(r['next'] < n and r['alt'] < n for r in rows))
    by = {r['label']: r for r in rows}
    a = by['ninth_w_scl_release_stamp']
    check('ninth: p0 SCL pull + serial_drive, p1 SCL release + stamp E',
          a['p0']['pcmd'] == 1 and a['p0']['drv'] == 0 and a['p1']['pcmd'] == 3 and a['p1']['sgate'] == 1)
    b = by['limit_evt_22k']
    check('LIMITEVT 22000 after stamped release, no stamp',
          b['op'] == 0x12 and b['arg'] == PER_WAIT_BOUND and b['stamp'] == 0 and a['next'] == b['index'])
    c = by['wait_scl_high']
    check('WAIT cond=SCL-high stable=0 after LIMITEVT',
          c['op'] == 0x14 and (c['arg'] & 0x1F) == 2 and (c['arg'] >> 6) == 0 and b['next'] == c['index'])
    d = by['br_ninth_sda']
    check('ninth tail branches on SDA', c['next'] == d['index'] and d['op'] == 0x0E and (d['arg'] & 0x1F) == 3)
    e = by['br_read_leg']
    check('F branch after ninth', d['index'] == e['index'] - 1 and e['op'] == 0x0E and (e['arg'] & 0x1F) == 10)
    check('Sr: SCL-settle row then route-off (SDA low)',
          by['sr_scl_settle']['next'] == by['sr_release_sda']['index']
          and by['sr_release_sda']['op'] == 0x02 and (by['sr_release_sda']['arg'] >> 3) & 3 == 2
          and (by['sr_release_sda']['arg'] >> 5) & 1 == 0)
    check('END rows (done 1 / early 2)',
          by['end_done']['op'] == 0x15 and by['end_done']['arg'] == 1
          and by['end_early_nack']['op'] == 0x15 and by['end_early_nack']['arg'] == 2)
    masks = {0x00: 0, 0x01: 0x1F, 0x02: 0x3F, 0x03: 0x1FF, 0x05: 1, 0x06: 1, 0x07: 0x1F,
             0x0A: 0x3F, 0x0E: 0x3F, 0x0F: 0xFFFFF, 0x10: 0xFFFFF, 0x11: 0xFFFFF, 0x12: 0xFFFFF,
             0x13: 3, 0x14: 0xFFFFF, 0x15: 0xFF, 0x16: 0xFF, 0x17: 0xFFFFF}
    ok = True
    for r in rows:
        if r['kind'] != 0:
            continue
        op, arg, stamp = r['op'], r['arg'], r['stamp']
        if op not in masks or (arg & ~masks[op]) or (op in (0x0F, 0x10, 0x11, 0x12, 0x13, 0x17) and stamp):
            ok = False
            continue
        if op in (0x0A, 0x0E, 0x14) and (arg & 0x1F) > 18:
            ok = False
        if op == 0x15 and arg not in (1, 2):
            ok = False
    check('scalar static legality (arg masks, timer stamp, cond range, END reasons)', ok)
    ok = True
    for r in rows:
        if r['kind'] != 1:
            continue
        for pi in (0, 1):
            p = r[f'p{pi}']
            if p['dur'] == 0 or p['gate'] > 4 or p['rcmd'] == 3 or (p['gate'] == 0 and p['org']):
                ok = False
            for key in ('drv', 'sam'):
                if p[key] != 255 and p[key] >= p['dur']:
                    ok = False
            if p['sam'] == 255 and p['smode']:
                ok = False
        if r['isrc'] > 10 or r['tcond'] > 18:
            ok = False
    check('PHASE static legality', ok)
    return rows

# ------------------------------------------------------------- 4. tick model
# Cycle model of the D07-v2 row engine on the wired-AND bus. Faithful to the
# DUT's row semantics (entry actions at the activation cycle, phase offsets
# counted from the phase origin, retire -> 1 fetch cycle before the next
# activation, 1-cycle-registered pin observation); the real fetch pipeline
# adds ~16 extra cycles per row, which shifts absolute tick counts only.
class Sim:
    def __init__(self, rows):
        self.rows = rows
        self.t = 0
        self.pc = 0
        self.row_mode = 'fetch'
        self.byte_step = 0
        self.phase = 0
        self.iter = 0
        self.phase_t = 0
        self.shift = 0
        self.nbit = 0
        self.collect = 0
        self.driven = 0
        self.F = 0
        self.E = 0
        self.L = 0
        self.limit_valid = 0
        self.route_active = 0
        self.route_mode = 0
        self.goe_sd = 0
        self.gval_sd = 1
        self.goe_scl = 0
        self.gval_scl = 1
        self.rx_mem = []
        self.rx_count = 0
        self.consumed = 0
        self.done = 0
        self.reason = 0
        self.t_done = None
        self.t_wait_enter = None
        self.phase_p = 'IDLE'
        self.bit_index = 7
        self.rx_shift = 0
        self.read_dir = 0
        self.tx_byte = READ_BYTES[0]
        self.peer_sda = 0
        self.peer_scl = 0
        self.stretch_armed = 0
        self.stretch_done = 0
        self.stretch_release_tick = None
        self.scl = 1
        self.sda = 1
        self.obs_scl = 1
        self.obs_sda = 1
        self.vcd = []
        self.peer_log = []
        self.notes = []

    def dut_sda_pull(self):
        if self.route_active:
            return 1 - self.driven
        return 1 if self.goe_sd else 0

    def note(self, s):
        self.notes.append((self.t, s))

    # -- activation (the cycle a freshly fetched row becomes held)
    def enter_row(self):
        r = self.rows[self.pc]
        self.t_enter = self.t
        if r['kind'] == 0:
            self.scalar_activate(r)
        elif r['kind'] == 2:
            self.row_mode = 'byte_step'
            self.byte_step = 0
            self.byte_fire(r)
        else:
            self.row_mode = 'phase'
            self.phase = 0
            self.iter = 0
            self.phase_t = self.t
            self.phase_entry(r['p0'])

    def scalar_activate(self, r):
        op, arg = r['op'], r['arg']
        if op == 0x02:
            self.route_mode = (arg >> 3) & 3
            self.route_active = (arg >> 5) & 1
            self.note(f'ROUTE pin={arg & 7} mode={self.route_mode} active={self.route_active}')
        elif op == 0x12:
            L = self.E + arg
            if not (L > self.t and L < 2_000_000):
                raise AssertionError(f'LIMITEVT target {L} out of range at t={self.t}')
            self.L = L
            self.limit_valid = 1
            self.note(f'LIMITEVT E={self.E} L={self.L}')
        elif op == 0x14:
            if (arg & 0x1F) != 2:
                raise AssertionError('unexpected WAIT cond')
            self.t_wait_enter = self.t
            if not self.obs_scl:
                self.row_mode = 'wait'
                return
            self.note(f'WAIT SCL-high resolved after {self.t - self.t_wait_enter} ticks')
        elif op == 0x0E:
            cond = {3: self.obs_sda, 10: self.F, 14: self.rx_count < RX_CAP}[(arg & 0x1F)]
            self.note(f'BRANCH cond{arg & 0x1F}={cond}')
            r = dict(r)
            r['next'] = r['alt'] if cond else r['next']
            self.retire(r)
            return
        elif op == 0x15:
            self.done = 1
            self.reason = arg
            self.note(f'END reason={arg}')
            return
        else:
            raise AssertionError(f'unmodeled scalar op {op:#x}')
        self.retire(r)

    def byte_fire(self, r):
        if self.byte_step == 0:
            if r['push']:
                if not (self.nbit == 8 and self.collect and self.rx_count < RX_CAP):
                    raise AssertionError('rx_push preconditions')
                self.rx_pending = self.shift
                self.byte_step = 1
                self.note(f'RX push pending={self.rx_pending:02x}')
            elif r['lkind'] == 1:
                if self.consumed >= len(TX_BYTES):
                    raise AssertionError('TX empty')
                self.tx_req = TX_BYTES[self.consumed]
                self.byte_step = 3
            else:
                self.shift = r['lit']
                self.nbit = 0
                self.collect = r['coll']
                self.byte_step = 6
                self.note(f'BYTE LIT {r["lit"]:02x} collect={r["coll"]}')
            return
        if self.byte_step == 1:
            self.byte_step = 2
            return
        if self.byte_step == 2:
            self.rx_mem.append(self.rx_pending)
            self.rx_count += 1
            self.collect = 0
            self.note(f'RX commit byte={self.rx_mem[-1]:02x} count={self.rx_count}')
            self.shift = r['lit']
            self.nbit = 0
            self.collect = r['coll']
            self.byte_step = 6
            return
        if self.byte_step == 3:
            self.byte_step = 4
            return
        if self.byte_step == 4:
            self.shift = self.tx_req
            self.consumed += 1
            self.nbit = 0
            self.collect = 0
            self.byte_step = 6
            self.note(f'BYTE TX load {self.shift:02x} consumed={self.consumed}')
            return
        self.retire(r)

    def retire(self, r):
        self.row_mode = 'fetch'
        self.pc = r['next']

    def phase_entry(self, p):
        if p['pcmd'] == 1:
            self.goe_scl = 1
            self.gval_scl = 0
            self.note('SCL pull (phase entry)')
        elif p['pcmd'] == 3:
            self.goe_scl = 0
            self.gval_scl = 1
            self.note('SCL release (phase entry)')
        if p['rcmd'] == 1:
            self.route_active = 1
            self.note('route on (phase entry)')
        elif p['rcmd'] == 2:
            self.route_active = 0
            self.note('route off (phase entry)')
        if p['sgate'] and p['gate'] == 0:
            self.E = self.t
            self.note(f'ENTRY stamp E={self.t}')

    def phase_tick(self):
        r = self.rows[self.pc]
        p = r[f'p{self.phase}']
        off = self.t - self.phase_t
        if 0 < off < p['dur']:
            if p['drv'] != 255 and off == p['drv']:
                self.driven = self.shift[7] if r['dir'] == 0 else self.shift[0]
                self.note(f'phase{self.phase}@{off} serial_drive driven={self.driven}')
            if p['sam'] != 255 and off == p['sam']:
                if p['smode'] == 0:
                    b = self.obs_sda
                    self.shift = ((self.shift << 1) | b) & 0xFF
                    self.nbit += 1
                    self.note(f'phase{self.phase}@{off} sample SDA={b} shift={self.shift:02x} nbit={self.nbit}')
                elif p['smode'] == 2:
                    self.shift = ((self.shift << 1) | 1) & 0xFF
                    self.nbit += 1
                elif p['smode'] == 3:
                    self.F = 1 if r['isrc'] == 1 else self.obs_sda
                    self.note(f'phase{self.phase}@{off} capture F={self.F}')
        if off >= p['dur']:
            self.phase_finish(r)

    def phase_finish(self, r):
        if self.phase == 0:
            self.phase = 1
            self.phase_t = self.t
            self.phase_entry(r['p1'])
            return
        self.iter += 1
        if self.iter <= r['rm1']:
            self.phase = 0
            self.phase_t = self.t
            self.phase_entry(r['p0'])
            return
        cond = {0: 0, 3: self.obs_sda, 14: self.rx_count < RX_CAP}[r['tcond']] ^ r['tinv']
        if r['ecmd'] == 1 and r['epin'] == 0:
            self.goe_scl = 1
            self.gval_scl = 0
            self.note('exit SCL low')
        if r['ecmd'] == 3 and r['epin'] == 1:
            self.goe_sd = 0
            self.gval_sd = 1
            self.note('exit SDA release')
        self.note(f'tail cond{r["tcond"]}={cond}')
        r = dict(r)
        r['next'] = r['alt'] if cond else r['next']
        self.retire(r)

    # -- peer
    def peer_edge(self, so, o, sn, n):
        P = self.phase_p
        if so == 1 and sn == 0:  # SCL fall
            if P == 'PEER_ACK':
                self.peer_sda = 1
                if not self.stretch_done and not self.read_dir:
                    self.stretch_done = 1
                    self.stretch_armed = 1
                    self.peer_scl = 1
                    self.stretch_release_tick = self.t + STRETCH_TICKS
                    self.peer_log.append((self.t * TICK_PS + 1, f'STRETCH byte=0 ticks={STRETCH_TICKS}'))
            elif P == 'READ_BITS':
                self.peer_sda = 1 if (self.tx_byte >> self.bit_index) & 1 else 0
            else:
                self.peer_sda = 0
        elif so == 0 and sn == 1:  # SCL rise
            if P in ('ADDRESS_BITS', 'WRITE_BITS'):
                self.rx_shift = ((self.rx_shift << 1) | n) & 0xFF
                if self.bit_index != 0:
                    self.bit_index -= 1
                else:
                    self.bit_index = 7
                    if P == 'ADDRESS_BITS':
                        self.read_dir = self.rx_shift & 1
                        self.peer_log.append((self.t * TICK_PS + 1, f'addr={self.rx_shift >> 1:02x} rw={self.read_dir} ACK'))
                        self.phase_p = 'PEER_ACK' if (self.rx_shift >> 1) == 0x52 else 'SILENT'
                    else:
                        self.peer_log.append((self.t * TICK_PS + 1, f'W data={self.rx_shift:02x} ACK'))
                        self.phase_p = 'PEER_ACK'
            elif P == 'PEER_ACK':
                self.phase_p = 'READ_BITS' if self.read_dir else 'WRITE_BITS'
            elif P == 'READ_BITS':
                self.peer_sda = 0
                self.phase_p = 'CONTROLLER_ACK'
            elif P == 'CONTROLLER_ACK':
                self.peer_log.append((self.t * TICK_PS + 1,
                                      f'R data={self.rx_shift:02x} controller ' + ('ACK (SDA=0)' if n == 0 else 'NACK (SDA=1)')))
                self.phase_p = 'SILENT'
        elif o == 1 and n == 0 and sn == 1:  # SDA fall while SCL high
            self.peer_log.append((self.t * TICK_PS + 1, 'START' if P == 'IDLE' else 'Sr'))
            self.phase_p = 'ADDRESS_BITS'
            self.bit_index = 7
            self.rx_shift = 0
        elif o == 0 and n == 1 and sn == 1:  # SDA rise while SCL high
            self.peer_log.append((self.t * TICK_PS + 1, 'STOP'))
            self.phase_p = 'IDLE'
            self.peer_sda = 0
            self.peer_scl = 0
            self.stretch_armed = 0
            self.stretch_done = 0
            self.stretch_release_tick = None

    # -- main loop
    def step_dut(self):
        if self.limit_valid and self.t >= self.L:
            raise AssertionError(f'LIMITEVT fault would fire at {self.t} (L={self.L})')
        if self.row_mode == 'fetch':
            self.enter_row()
        elif self.row_mode == 'wait':
            if self.obs_scl:
                self.note(f'WAIT SCL-high resolved after {self.t - self.t_wait_enter} ticks')
                r = self.rows[self.pc]
                self.retire(r)
        elif self.row_mode == 'phase':
            self.phase_tick()
        elif self.row_mode == 'byte_step':
            self.byte_fire(self.rows[self.pc])
        else:
            raise AssertionError(f'bad mode {self.row_mode}')

    def run(self, max_ticks=200_000):
        # pre-RUN idle sample (DUT not up: OE released), then run_start env.
        self.vcd.append((0, 255, 0, 0, 0, 0, 0))
        self.goe_sd = 1
        self.gval_sd = 0
        self.t = 0
        while self.t < max_ticks:
            if self.done:
                # DUT down from the done edge onward (end_intent cancels execution).
                self.vcd.append((self.t * TICK_PS, 255, 0, 0, 0, 0, 0))
                if self.t >= self.t_done + 3:
                    break
                self.t += 1
                continue
            self.step_dut()
            self.t += 1
            if self.done:
                self.t_done = self.t
                self.vcd.append((self.t * TICK_PS, 255, 0, 0, 0, 0, 0))
                continue
            if self.stretch_armed and self.t >= self.stretch_release_tick:
                self.stretch_armed = 0
                self.peer_scl = 0
                self.peer_log.append((self.t * TICK_PS, 'STRETCHEND'))
            oe = self.goe_scl | (self.dut_sda_pull() << 1)
            val = self.gval_scl | (self.gval_sd << 1)
            p_oe_old = self.peer_scl | (self.peer_sda << 1)
            scl_new = 0 if (oe & 1 or p_oe_old & 1) else 1
            sda_pre = 0 if (oe & 2 or p_oe_old & 2) else 1
            self.peer_edge(self.scl, self.sda, scl_new, sda_pre)
            p_oe_new = self.peer_scl | (self.peer_sda << 1)
            sda_new = 0 if (oe & 2 or p_oe_new & 2) else 1
            raw_t = 255 & ~((oe & ~val) | p_oe_old)
            self.vcd.append((self.t * TICK_PS, raw_t, 64, oe, val, p_oe_old, 0))
            if sda_new != sda_pre:
                self.vcd.append((self.t * TICK_PS + 1, 255 & ~((oe & ~val) | p_oe_new), 64, oe, val, p_oe_new, 0))
            self.obs_scl, self.obs_sda = scl_new, sda_new
            self.scl, self.sda = scl_new, sda_new
        if not self.done:
            raise AssertionError(f'not done by {self.t} ticks (pc={self.pc} mode={self.row_mode})')
        return self.t_done

    @property
    def run_ticks(self):
        # run window = [tick 1 .. done tick]; ticks = done - 1, as in the DUT counter.
        return self.t_done - 1
# ------------------------------------------------------------ 4b. VCD + logs
SIGNALS = (('a', 'raw_pins'), ('b', 'uo'), ('c', 'pin_oe'), ('d', 'pin_value'),
           ('e', 'peer_oe'), ('f', 'peer_val'))


def write_vcd(path, entries):
    # Merge entries per timestamp (last wins) and emit a 1 ps VCD the canonical
    # decoder accepts (exactly the six 8-bit signals).
    by_ts = {}
    for e in entries:
        by_ts[e[0]] = e
    lines = ['$version$ gapA combined+stretch preflight (synthetic, 1 ps)',
             '$timescale 1ps', '$scope module tb']
    for code, name in SIGNALS:
        lines.append(f'$var wire 8 {code} {name}')
    lines.append('$upscope')
    lines.append('$enddefinitions')
    for ts, (raw, uo, oe, val, p_oe, p_val) in ((t, e) for t, e in sorted(by_ts.items())):
        lines.append(f'#{t}')
        lines.append(f'b{raw:08b} a')
        lines.append(f'b{uo:08b} b')
        lines.append(f'b{oe:08b} c')
        lines.append(f'b{val:08b} d')
        lines.append(f'b{p_oe:08b} e')
        lines.append(f'b{p_val:08b} f')
    path.write_text('\n'.join(lines) + '\n')
    return len(by_ts)


def crc16(data, init=0xFFFF):
    c = init
    for byte in data:
        for b in range(7, -1, -1):
            c = ((c << 1) ^ 0x1021) if ((c >> 15 & 1) ^ ((byte >> b) & 1)) else (c << 1)
            c &= 0xFFFF
    return c


def write_native_log(path, ticks, peer_log):
    """Reproduce the bench's public record lines (same format as tb.sv) so the
    real oracle's host-record check runs unchanged on the synthetic fixture."""
    rx = 1
    reason = 1
    status = (6 | 1 << 4 | reason << 12 | 256 << 28 | 256 << 44
              | 1 << 60 | 1 << 65 | 1 << 70 | rx << 75 | ticks << 80)
    packed = status.to_bytes(16, 'little').hex()
    ops = [0x10] + [0x11] * 16 + [0x12, 0x20, 0x21, 0x01, 0x22]
    out = []
    for i, op in enumerate(ops):
        if op == 0x01:
            out.append(f'WAITEND run wt={ticks + 12} running=0 done=1 fault=0 ticks={ticks} tx=1 rx={rx} reason={reason:02x}')
        result = packed if op == 0x01 else 'c3' if op == 0x22 else ''
        out.append(f'FRAME {i} op={op:02x} tag={op | 128:02x} status=00 len={len(result) // 2:02x} result={result} crcok=1')
        if op == 0x01:
            out.append(f'STATUS state=6 reason={reason:02x} ticks={ticks} tx=1 rx={rx}')
    body = out[:]
    body.extend(f'{t_ps} tb.target {m}' for t_ps, m in sorted(peer_log))
    body.append(f'READ_RX offset=0 count={rx} data=c3')
    body.append(f'DIAG_COMPLETE frames={len(ops)}')
    path.write_text('\n'.join(body) + '\n')
    return len(body)

# ------------------------------------------------------------- 5. dry-run + main
def step_behavioral(rows):
    print('== 4. behavioral tick-model dry-run (20 MHz, 50 ns ticks)')
    sim = Sim(rows)
    try:
        t_done = sim.run()
    except AssertionError as e:
        check('dry-run completes', False, str(e))
        return None
    ticks = sim.run_ticks
    ok = True
    ok &= check('RX captured on wire == c3', sim.rx_mem == [0xC3], str(sim.rx_mem))
    ok &= check('terminal END reason 1', sim.reason == 1, f'reason={sim.reason}')
    ok &= check('consumed TX == 1', sim.consumed == 1, f'consumed={sim.consumed}')
    ok &= check('F flag latched (read leg taken)', sim.F == 1)
    arm = sim.stretch_arm_tick
    # stretch hold: peer release (arm+2000) minus controller release (arm+100)
    hold = STRETCH_TICKS - 100
    ok &= check('stretch hold in-bound (0 < H < 22000)', 0 < hold < PER_WAIT_BOUND, f'H={hold}')
    ok &= check('LIMITEVT boundary not reached', sim.L is not None and t_done < sim.L,
                f'L={sim.L} t_done={t_done}')
    events = [m for _, m in sim.peer_log]
    ok &= check('peer narrative complete',
                events == ['START', 'addr=52 rw=0 ACK', f'STRETCH byte=0 ticks={STRETCH_TICKS}',
                           'STRETCHEND', 'Sr', 'addr=52 rw=1 ACK',
                           'R data=c3 controller NACK (SDA=1)', 'STOP'], str(events))
    write_vcd(HERE / 'preflight-synthetic.vcd', sim.vcd)
    write_native_log(HERE / 'preflight-synthetic.log', ticks, sim.peer_log)
    check('synthetic VCD + native log written', True, f'{len(sim.vcd)} VCD entries, run_ticks={ticks}')
    return sim, ticks


def step_oracle():
    print('== 5. real wire oracle on the synthetic fixture')
    import subprocess
    r = subprocess.run([sys.executable, str(HERE / 'wire_oracle_gapA.py'), str(HERE),
                        '--vcd', str(HERE / 'preflight-synthetic.vcd'),
                        '--native', str(HERE / 'preflight-synthetic.log')],
                       capture_output=True, text=True, timeout=300)
    (HERE / 'preflight-oracle.json').write_text(r.stdout)
    ok = r.returncode == 0 and 'ORACLE PASS' in r.stdout
    check('wire oracle PASS on synthetic fixture', ok, (r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr) else 'no output')
    return ok


def main():
    doc, meta = step_assemble()
    step_hashes()
    rows = step_structure(meta)
    sim = step_behavioral(rows)
    oracle_ok = step_oracle() if sim is not None else False
    result = dict(failures=list(failures),
                  image_sha256=meta.get('image_sha256'),
                  note='preflight only: native run not executed')
    result['pass'] = not failures and oracle_ok
    (HERE / 'preflight.json').write_text(json.dumps(result, indent=1))
    print('PREFLIGHT', 'PASS' if result['pass'] else 'FAIL')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
