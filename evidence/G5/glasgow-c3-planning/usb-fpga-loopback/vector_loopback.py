# Executed by `glasgow script` in the stock benchmark applet context.
from glasgow.applet.internal.benchmark import Mode
old = bytes.fromhex('00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d d2')
new = bytes(range(0x60, 0x70))
await self._pipe.reset()
await self._mode.set(Mode.LOOPBACK.value)
for label, tx in [('spi-fixture-bytes', old), ('distinct-control', new)]:
    before = await self._count
    await self._pipe.send(tx)
    await self._pipe.flush()
    rx = bytes(await self._pipe.recv(len(tx)))
    after = await self._count
    print(f'{label} tx={tx.hex()} rx={rx.hex()} counter_delta={after-before}', flush=True)
    if rx != tx or after-before != len(tx):
        raise ValueError('FPGA FIFO byte comparison or on-board counter failed')
