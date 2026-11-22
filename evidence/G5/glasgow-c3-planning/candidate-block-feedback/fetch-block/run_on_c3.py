"""Operator-only Linux/Glasgow C3 run. Loads a volatile FPGA image, never programs EEPROM.
Invoke from this bundle's directory with the matching Glasgow tool environment.
"""
import argparse, asyncio, hashlib, os
from fixture import Fixture, HERE
from glasgow.hardware.device import (GlasgowDevice, GlasgowDeviceConfig, VID_QIHW,
    PID_GLASGOW, CUR_API_LEVEL)
from glasgow.support.usb import libusb1 as usb

SHA256 = 'd26e988832decfc443443c12d9d1a2978f71e4dd5f314ced567d56706fe0180a'

async def select_current(serial):
    # GlasgowDevice.find() can upload FX2 firmware to devices with mismatched API.
    # Require the one isolated C3 to be already enumerated with matching firmware.
    ctx = usb.Context()
    candidates = [u for u in await ctx.get_devices() if
                  (u.vendor_id, u.product_id) == (VID_QIHW, PID_GLASGOW)]
    if len(candidates) != 1:
        raise RuntimeError('require exactly one already-enumerated Glasgow')
    u, = candidates
    if GlasgowDeviceConfig.decode_revision(u.version & 255) != 'C3' or u.version >> 8 != CUR_API_LEVEL:
        raise RuntimeError('require C3 and currently supported FX2 API; refusing firmware load')
    await u.open()
    try:
        if u.serial_number != serial:
            raise RuntimeError(f'serial mismatch: {u.serial_number!r}')
    finally:
        await u.close()
    return GlasgowDevice(ctx, u)

async def observe(f):
    ctl = await f.ctl.get()
    async def cmd(op, active=0, payload=0):
        nonlocal ctl
        await f.payload.set(payload)
        ctl = ((ctl ^ 0x80) & 0x80) | (active << 3) | op
        await f.ctl.set(ctl)
    rows = []
    async def snapshot(label, want_s, want_a, pattern=None):
        s, a = await f.status.get(), await f.accepts.get()
        record = '-'
        if s & 0x400:
            lanes = b''.join([int(await w.get()).to_bytes(4, 'little') for w in f.words])
            record = lanes[::-1].hex() # packed Verilog notation; lane 0 at right
        row = f'OBS {num} {label} {s:04x} {a} {record}'
        print(row, flush=True)
        rows.append(row)
        if (s, a) != (want_s, want_a) or (pattern is not None and record != pattern[::-1].hex()):
            raise ValueError(f'mismatch at vector {num}, {label}')
    vectors = [bytes.fromhex('00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d d2'),
               bytes(range(0x60, 0x70))]
    for num, vec in enumerate(vectors, 1):
        await cmd(1); await snapshot('clear', 0, 0)
        await cmd(2); await snapshot('begin', 0x800, 0)
        for i, b in enumerate(vec):
            await cmd(3, payload=i << 8 | b)
            if await f.status.get() != 0x801+i:
                raise ValueError(f'write failed at vector {num}, byte {i}')
        await snapshot('loaded', 0x810, 0)
        await cmd(4); await snapshot('seal', 0x210, 0)
        await cmd(0, 1, 0xf00)
        if await f.status.get() != 0x210:
            raise ValueError('unexpected ready at unaligned address')
        await f.payload.set(0); await snapshot('ready', 0x2210, 0)
        await cmd(5, 1); await snapshot('fetch', 0x610, 1, vec)
        await cmd(6, 1); await snapshot('cancel-low', 0x2210, 1)
        await cmd(5, 1); await snapshot('refetch', 0x610, 2, vec)
        await cmd(7, 1); await snapshot('cancel-high', 0x10, 2)
        await cmd(5, 1); await snapshot('rejected', 0x4010, 2)
    if rows != (HERE / 'expected.txt').read_text().splitlines():
        raise ValueError('USB vs expected transcript mismatch')

async def run(serial):
    os.environ['GLASGOW_TOOLCHAIN'] = 'builtin'
    f = Fixture()
    plan_id = f.assembly.artifact().bitstream_id
    path = HERE / 'c3-fetch.bin'
    image = path.read_bytes()
    if hashlib.sha256(image).hexdigest() != SHA256 or image[:8] != plan_id:
        raise RuntimeError('file hash/design ID mismatch; refusing to load')
    dev = await select_current(serial)
    await dev.open()
    try:
        va, vb = await dev.get_voltage('A'), await dev.get_voltage('B')
        if va != 0 or vb != 0:
            raise RuntimeError(f'expected ports unpowered; configured A={va}, B={vb} V')
        print(f'C3 {serial}, Vio A={va} B={vb}; prebuilt={SHA256} id={plan_id.hex()}', flush=True)
        with path.open('rb') as binfile:
            await f.assembly.start(dev, _bitstream_file=binfile)
        if await dev.bitstream_id() != plan_id:
            raise RuntimeError('runtime ID mismatch')
        await observe(f)
        print('PASS: USB block-only observations match both native reference cases', flush=True)
    finally:
        await dev.close()  # no pipes; does not restore the previous volatile FPGA image

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serial', required=True)
    args = parser.parse_args()
    asyncio.run(run(args.serial))
