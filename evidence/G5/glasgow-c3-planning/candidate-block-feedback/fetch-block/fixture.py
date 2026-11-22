"""Pin-free C3 block fixture; no applet port, voltage, pull, or LED requests."""
from pathlib import Path
from amaranth import Elaboratable, Module, Instance, Signal, ClockSignal
from glasgow.hardware.assembly import HardwareAssembly

HERE = Path(__file__).resolve().parent

class FetchComponent(Elaboratable):
    def __init__(self):
        self.ctl = Signal(8)
        self.payload = Signal(16)
        self.status = Signal(16)
        self.accepts = Signal(8)
        self.record = [Signal(32, name=f"word{i}") for i in range(4)]

    def elaborate(self, platform):
        from amaranth import Cat
        for name in ["g2_record_fetch.sv", "fetch_usb.sv"]:
            platform.add_file(name, (HERE / name).read_text())
        m = Module()
        m.submodules.fetch_usb = Instance("fetch_usb", i_clk=ClockSignal(),
            i_ctl=self.ctl, i_payload=self.payload, o_status=self.status,
            o_record_o=Cat(*self.record), o_accepts=self.accepts)
        return m

class Fixture:
    def __init__(self):
        self.assembly = a = HardwareAssembly(revision="C3")
        c = a.add_submodule(FetchComponent(), name="fetch_component")
        self.ctl = a.add_rw_register(c.ctl)
        self.payload = a.add_rw_register(c.payload)
        self.status = a.add_ro_register(c.status)
        self.accepts = a.add_ro_register(c.accepts)
        self.words = [a.add_ro_register(w) for w in c.record]
