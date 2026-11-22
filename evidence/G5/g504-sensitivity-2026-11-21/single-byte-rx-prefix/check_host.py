"""Check the accepted host wire traffic of the B17 one-RX fixture (no DUT imports)."""
from binascii import crc_hqx
from itertools import groupby
from pathlib import Path
import re


def require(ok, message):
    if not ok:
        raise ValueError(message)


def accepted(lines):
    for lineno, line in enumerate(lines, 1):
        mark = re.search(r"\bACCEPT\b", line)
        if mark:
            m = re.fullmatch(r"ACCEPT frame=(\d+) side=([HR]) nib=([0-9a-fA-F])", line[mark.start():].strip())
            require(m, f"line {lineno}: malformed ACCEPT: {line.rstrip()}")
            yield (int(m[1]), m[2]), int(m[3], 16)


def crc(data):
    return crc_hqx(data, 0xffff).to_bytes(2, 'little')


def wire_groups(lines):
    for key, events in groupby(accepted(lines), key=lambda event: event[0]):
        nibs = [n for _, n in events]
        require(len(nibs) % 2 == 0, f"{key}: odd nibble count")
        raw = bytes(lo | hi << 4 for lo, hi in zip(nibs[::2], nibs[1::2]))
        overhead = 4 if key[1] == 'H' else 5
        require(len(raw) >= overhead and len(raw) == raw[1] + overhead, f"{key}: bad length {raw.hex()}")
        require(raw[-2:] == crc(raw[:-2]), f"{key}: bad CRC {raw.hex()}")
        yield key, raw


# B17 OP_STAT concatenation, starting at bit 0; unused bits must be zero.
STATUS = [('state',4,6), ('image_valid',1,1), ('armed',1,0), ('sticky',1,0),
          ('partial_rx',1,0), ('reserved_flags',4,0), ('reason',8,2),
          ('sticky_reason',8,0), ('declared_len',16,256), ('accepted',16,256),
          ('armed_tx',5,2), ('consumed_tx',5,2), ('armed_rx',5,2), ('rx_count',5,1),
          ('run_ticks',21,8367), ('reserved_high',27,0)]


def status_fields(data, error):
    bits = int.from_bytes(data, 'little')
    fields = {}
    for name, width, default in STATUS:
        value = bits & ((1 << width) - 1)
        expected = {'sticky': int(error != 0), 'sticky_reason': error}.get(name, default)
        require(value == expected, f"STATUS {name}: got {value}, expected {expected}")
        fields[name] = value
        bits >>= width
    return fields


def check(log_path, image_bytes, reads):
    """Validate exact requests and replies; raise ValueError on missing/invalid traffic."""
    image = bytes(image_bytes)
    require(len(image) == 256, 'expected 16 rows of 16 bytes')
    codes = [st for off, n, st in reads]
    require(codes in ([0, 0], [5]), 'expected two OK reads or one RANGE read')
    begin = bytes.fromhex('28 c1 01 00 01 00 00') + crc(image) + bytes.fromhex('03 03 02 00')
    cmds = [(0x10, begin, 0), *((0x11, bytes([i, 0]) + image[i:i+16], 0) for i in range(0,256,16)),
            (0x12, b'', 0), (0x20, bytes.fromhex('02 02 a4 3c'), 0), (0x21, b'\xc3\x3c', 0), (1, b'', 0)]
    for off, n, st in reads:
        require(st == (0 if (off, n) == (0, 1) else 5), 'READ_RX status conflicts with RX count=1')
        cmds.append((0x22, bytes([off, n]), st))
    cmds.append((1, b'', 0))

    with Path(log_path).open() as stream:
        groups = list(wire_groups(stream))
    require(len(groups) == 2 * len(cmds), f'expected {2 * len(cmds)} wire groups, got {len(groups)}')
    frames, statuses, results = [], [], []
    for i, (op, payload, st) in enumerate(cmds):
        (hk, h), (rk, r) = groups[2*i:2*i+2]
        require((hk, rk) == ((i,'H'), (i,'R')), f'frame {i}: unexpected order/side {hk} {rk}')
        require(h[:-2] == bytes([op,len(payload)]) + payload, f'frame {i}: wrong request {h.hex()}')
        require(r[0] == op | 0x80 and r[2] == st, f'frame {i}: wrong reply tag/status {r.hex()}')
        data = r[3:-2]
        if op == 1:
            require(len(data) == 16, f'frame {i}: wrong STATUS length')
            statuses.append(status_fields(data, codes[-1] if statuses else 0))
        else:
            expected = b'\xc3' if op == 0x22 and st == 0 else b''
            require(data == expected, f'frame {i}: result {data.hex()} != {expected.hex()}')
            if op == 0x22:
                results.append(dict(offset=payload[0], count=payload[1], status=st, data_hex=data.hex()))
        frames.append(dict(frame=i, op=op, request_hex=h.hex(), reply_hex=r.hex()))
    return dict(frames=frames, status_before=statuses[0], status_after=statuses[1], reads=results,
                frame_count=len(frames), write_count=16, write_bytes=len(image),
                h_nibbles=sum(2*len(raw) for (_, side), raw in groups if side == 'H'),
                r_nibbles=sum(2*len(raw) for (_, side), raw in groups if side == 'R'),
                read_bytes_returned=sum(len(row['data_hex'])//2 for row in results))
