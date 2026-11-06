from pathlib import Path
import bisect
import json
import sys

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
NS = 1000000  # femtoseconds per nanosecond, conversion only

class NativeStudy:
    """Final value per native recorded timestamp; no interpolation/repair."""
    def __init__(self, path):
        self.path = Path(path)
        self.raw = json.loads(self.path.read_text())
        unit_fs = dict(fs=1, ps=1000, ns=1000000, us=1000000000, ms=1000000000000, s=1000000000000000)
        self.scale = int(self.raw['timescale']['magnitude']) * unit_fs[self.raw['timescale']['unit']]
        rows = {}
        for event in self.raw['events']:
            t = int(event['time']) * self.scale
            for name, value in event.get('changes', {}).items():
                rows.setdefault(name.removeprefix('s:'), {})[t] = value
        self.series = {}
        for name, values in rows.items():
            series = []
            for t, value in sorted(values.items()):
                if not series or value != series[-1][1]:
                    series.append((t, value))
            self.series[name] = series
        self.times = {n: [t for t, v in s] for n, s in self.series.items()}
        self.end = max(int(e['time']) * self.scale for e in self.raw['events'])
    def value(self, name, t):
        i = bisect.bisect_right(self.times[name], t) - 1
        return None if i < 0 else self.series[name][i][1]
    def number(self, name, t):
        v = self.value(name, t)
        assert v and set(v) <= {'0', '1'}, (name, t, v)
        return int(v, 2)
    def edges(self, name, rising=None):
        result = []
        prior = None
        for t, v in self.series[name]:
            if prior in ('0', '1') and v in ('0', '1') and prior != v:
                if rising is None or (v == '1') == rising:
                    result.append(t)
            prior = v
        return result

def bits_msb(w, line, times):
    value = 0
    for t in times:
        value = (value << 1) | w.number(line, t)
    return value

def check_uart():
    result = {}
    bit = 8680556000
    tx = NativeStudy(ROOT / 'uart/runs/tx-02/debug.json')
    top = 'uart_tx_tb.'
    start = tx.edges(top+'tx_pin', False)[0]
    assert tx.number(top+'tx_pin', start+bit//2) == 0
    times = [start+bit*3//2+i*bit for i in range(8)]
    decoded = sum(tx.number(top+'tx_pin', t) << i for i, t in enumerate(times))
    assert decoded == 0xa6
    assert tx.number(top+'tx_pin', start+bit*19//2) == 1
    complete = tx.edges(top+'tx_complete', True)[0]
    assert complete-start == 10*bit
    assert tx.number(top+'peer_received', tx.end) == decoded
    assert tx.number(top+'peer_checked', tx.end) == 1
    assert len(tx.edges(top+'peer_sample', True)) == 8
    for t in tx.edges(top+'tx_pin'):
        if start <= t <= complete:
            assert (t-start) % bit == 0
    result['tx'] = dict(run='uart/runs/tx-02', byte_hex=f'{decoded:02x}', start_ns=start/NS, bit_ns=bit/NS, frame_ns=(complete-start)/NS, complete_ns=complete/NS)
    for case in ['rx', 'rx_false_start', 'rx_bad_stop']:
        w = NativeStudy(ROOT / f'uart/runs/{case}-03/debug.json')
        p = 'uart_rx_tb.'
        # Select the first actual falling wire edge that remains low at the
        # half-bit validation center, not the producer's real-start marker.
        start = next(t for t in w.edges(p+'rx_pin', False)
                     if w.number(p+'rx_pin', t+bit//2)==0)
        strobes = [t for t in w.edges(p+'sample_strobe', True) if t >= start]
        assert len(strobes) == 10
        assert strobes == [start+bit//2+i*bit for i in range(10)]
        assert w.number(p+'rx_pin', strobes[0]) == 0
        decoded = sum(w.number(p+'rx_pin', t) << i for i, t in enumerate(strobes[1:9]))
        assert decoded == 0x5b
        bad = case == 'rx_bad_stop'
        assert w.number(p+'rx_pin', strobes[-1]) == (0 if bad else 1)
        assert w.number(p+'byte_valid', w.end) == (0 if bad else 1)
        assert w.number(p+'framing_fault', w.end) == int(bad)
        assert w.number(p+'received_byte', w.end) == (0 if bad else decoded)
        assert w.number(p+'false_start_count', w.end) == int(case=='rx_false_start')
        if case == 'rx_false_start':
            early = [t for t in w.edges(p+'sample_strobe', True) if t < start]
            assert len(early) == 1 and w.number(p+'rx_pin', early[0]) == 1
            assert not [t for t in w.edges(p+'byte_valid', True) if t < start]
        result[case] = dict(run=f'uart/runs/{case}-03', wire_byte_hex=f'{decoded:02x}', start_ns=start/NS, data_sample_ns=[t/NS for t in strobes[1:9]], stop_sample_ns=strobes[-1]/NS, valid=not bad, published_hex='00' if bad else f'{decoded:02x}')
    return result

def check_spi():
    result = {}
    for mode in range(4):
        w = NativeStudy(ROOT / f'spi/runs/mode{mode}-r2/debug.json')
        p = 'spi_study.'
        cpol, cpha = mode >> 1, mode & 1
        start = w.edges(p+'csn_pin', False)[0]
        end = w.edges(p+'csn_pin', True)[0]
        edges = [t for t in w.edges(p+'sclk_pin') if start < t < end]
        assert len(edges) == 16
        assert w.number(p+'sclk_pin', start) == cpol
        assert edges[0]-start == end-edges[-1] == 550*NS
        assert all(b-a == 500*NS for a, b in zip(edges, edges[1:]))
        samples = edges[cpha::2]
        mosi, miso = (bits_msb(w, p+n, samples) for n in ['mosi_pin','miso_pin'])
        assert (mosi, miso) == (0xa6, 0x3d)
        captures = w.edges(p+'controller_sample_strobe', True)
        assert captures == [t+75*NS for t in samples]
        assert w.edges(p+'peer_sample_strobe', True) == samples
        valids = w.edges(p+'peer_change_strobe', True)
        origins = ([start]+edges[1:-1:2]) if cpha==0 else edges[::2]
        assert valids == [t+65*NS for t in origins]
        assert bits_msb(w, p+'miso_pin', captures) == miso
        assert w.number(p+'controller_rx_complete', w.end) == miso
        assert w.number(p+'peer_rx_complete', w.end) == mosi
        assert w.number(p+'sclk_pin', end) == cpol
        assert samples[-1] == (edges[-1] if cpha else edges[-2])
        mosi_changes = w.edges(p+'mosi_pin')
        setups = []
        holds = []
        for t in samples:
            prior = max(x for x in mosi_changes if x <= t)
            following = min([x for x in mosi_changes if x > t]+[end])
            setups.append((t-prior)/NS)
            holds.append((following-t)/NS)
        assert min(setups) >= 100 and min(holds) >= 100
        assert all(w.number(p+'peer_miso_oe', t)==1 for t in samples+captures)
        result[str(mode)] = dict(run=f'spi/runs/mode{mode}-r2', mosi_hex=f'{mosi:02x}', miso_hex=f'{miso:02x}', sclk_edges=16, capture_count=8, first_sample_ns=samples[0]/NS, last_sample_ns=samples[-1]/NS, half_ns=500, cs_lead_lag_ns=550, capture_offset_ns=75, min_mosi_setup_ns=min(setups), min_mosi_hold_ns=min(holds))
    negative = json.loads((ROOT / 'spi/runs/negative-wrong-data-r1/result.json').read_text())
    assert not negative['ok'] and 'sample=3' in negative['error']
    return result

def check_i2c():
    result = {}
    cases = dict(fast='fast-04', standard='standard-02', fast_stretch='fast-stretch-02', standard_stretch='standard-stretch-02')
    for case, run in cases.items():
        w = NativeStudy(ROOT / f'i2c/runs/{run}/debug.json')
        p = 'i2c_study.'
        fast = case.startswith('fast')
        low, high = (1600,1000) if fast else (5400,4900)
        starts = [t for t in w.edges(p+'sda_pin', False) if w.number(p+'scl_pin', t)==1]
        stops = [t for t in w.edges(p+'sda_pin', True) if w.number(p+'scl_pin', t)==1]
        assert len(starts)==2 and len(stops)==1
        rises = w.edges(p+'scl_pin', True)
        falls = w.edges(p+'scl_pin', False)
        # One non-bit rise establishes repeated START and one establishes STOP.
        segments = [[t for t in rises if starts[0]<t<starts[1]][:-1], [t for t in rises if starts[1]<t<stops[0]][:-1]]
        assert list(map(len, segments)) == [18,18]
        groups = [seg[i:i+9] for seg in segments for i in range(0,len(seg),9)]
        decoded = [bits_msb(w,p+'sda_pin', group[:8]) for group in groups]
        acks = [w.number(p+'sda_pin', group[8]) for group in groups]
        assert decoded == [0xa4,0xa6,0xa5,0x3c] and acks == [0,0,0,1]
        # Check actual drive ownership, not only resolved decoded bytes.
        for index, group in enumerate(groups):
            for t in group[:8]:
                bit = w.number(p+'sda_pin', t)
                assert w.number(p+'c_sda_low', t) == (1-bit if index < 3 else 0)
                assert w.number(p+'t_sda_low', t) == (0 if index < 3 else 1-bit)
            assert w.number(p+'c_sda_low', group[-1]) == 0
            assert w.number(p+'t_sda_low', group[-1]) == int(index < 3)
        # ACK/NACK clock must include its trailing low before next START/STOP.
        ninth_falls = [min(t for t in falls if t > g[-1]) for g in groups]
        assert all(f < (starts[1] if i<2 else stops[0]) for i,f in enumerate(ninth_falls))
        data_rises = sum(segments, [])
        lows = [t-max(x for x in falls if x<t) for t in data_rises]
        highs = [min(x for x in falls if x>t)-t for t in data_rises]
        assert min(lows)==low*NS and min(highs)==high*NS
        assert all(t >= low*NS for t in lows) and all(t==high*NS for t in highs)
        periods = [b-a for seg in segments for a,b in zip(seg,seg[1:])]
        stretch_count = int('stretch' in case)
        assert periods.count((low+high+1000)*NS) == stretch_count
        assert all(t in ((low+high)*NS,(low+high+1000)*NS) for t in periods)
        assert (min(t for t in falls if t>starts[0])-starts[0])/NS >= (750 if fast else 4200)
        assert (min(t for t in falls if t>starts[1])-starts[1])/NS >= (750 if fast else 4200)
        assert (starts[1]-max(t for t in rises if t<starts[1]))/NS >= (750 if fast else 4900)
        assert (stops[0]-max(t for t in rises if t<stops[0]))/NS >= (750 if fast else 4200)
        sda_edges = w.edges(p+'sda_pin')
        data_changes = [t for t in sda_edges if t not in starts+stops]
        assert all(w.number(p+'scl_pin',t)==0 for t in data_changes)
        valid_delays = [(t-max(x for x in falls if x<t))/NS for t in data_changes]
        assert max(valid_delays) <= (800 if fast else 3000)
        setups = [(t-max([x for x in sda_edges if x<t]+[0]))/NS for t in data_rises]
        assert min(setups) >= (200 if fast else 300)
        for n in ['c_scl_data','c_sda_data','t_scl_data','t_sda_data']:
            assert all(v=='0' for t,v in w.series[p+n] if t>0)
            assert w.number(p+n,w.end)==0
        for n in ['c_scl_oe','c_sda_oe','t_scl_oe','t_sda_oe']:
            assert w.number(p+n,w.end)==0
        releases = w.edges(p+'c_scl_low',False)
        waits = []
        for t in releases:
            if w.number(p+'scl_pin',t)==0:
                hi = min(x for x in rises if x>t)
                waits.append((hi-t)/NS)
                # No nominal high timer/capture can consume a still-low line.
                assert w.number(p+'controller_waiting_high',t)==1
                assert not [x for x in w.edges(p+'controller_rx_sample') if t < x < hi]
        assert waits == ([1000] if 'stretch' in case else [])
        assert w.number(p+'controller_rx_byte',w.end)==0x3c
        assert w.number(p+'target_nack_sample',w.end)==1
        assert w.number(p+'done',w.end)==1
        assert w.number(p+'timeout_fault',w.end)==0
        assert (w.end-stops[0])/NS >= (1500 if fast else 4900)
        result[case] = dict(run=f'i2c/runs/{run}', wire_hex=[f'{v:02x}' for v in decoded], ninth_bits=acks, starts=2, stops=1, data_clock_count=36, low_min_ns=min(lows)/NS, high_min_ns=min(highs)/NS, ordinary_period_ns=low+high, frequency_khz=1000000/(low+high), stretched_wait_ns=waits, max_sda_change_after_fall_ns=max(valid_delays), min_sda_setup_ns=min(setups), terminal_free_ns=(w.end-stops[0])/NS)
    w = NativeStudy(ROOT/'i2c/runs/fast-stuck-02/debug.json')
    p = 'i2c_study.'
    fault = w.edges(p+'timeout_fault',True)[0]
    begin = w.edges(p+'controller_waiting_high',True)[0]
    assert fault-begin==1100000*NS
    assert w.number(p+'c_scl_oe',fault)==w.number(p+'c_sda_oe',fault)==0
    assert w.number(p+'scl_pin',w.end)==0  # peer holds line, controller cannot repair it
    result['stuck'] = dict(run='i2c/runs/fast-stuck-02', timeout_ns=(fault-begin)/NS, controller_released=True, actual_scl=0)
    return result

if __name__ == '__main__':
    report = dict(method='independent native debug timestamp-final pin decode; no waveform repair', uart=check_uart(), spi=check_spi(), i2c=check_i2c())
    OUT.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
