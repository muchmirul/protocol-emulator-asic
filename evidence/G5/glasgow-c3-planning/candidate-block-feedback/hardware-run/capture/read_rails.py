import sys, asyncio, json
sys.path.insert(0,sys.argv[1])
from run_on_c3 import select_current
async def main():
    serial=sys.argv[2]
    dev=await select_current(serial)
    await dev.open()
    try:
        rails={p:{"supply_V":await dev.get_voltage(p),"sense_V":await dev.measure_voltage(p)} for p in ("A","B")}
        print(json.dumps({"serial":serial,"rails":rails}),flush=True)
        if any(v!=0 for r in rails.values() for v in r.values()):
            raise SystemExit("Nonzero rail reading: stop")
    finally: await dev.close()
asyncio.run(main())
