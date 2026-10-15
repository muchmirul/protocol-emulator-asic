# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.triggers import Timer


def check_pins(dut, expected, phase):
    actual = int(dut.uo_out.value)
    assert actual == expected, f"{phase}: expected output {expected}, got {actual}"
    assert int(dut.uio_out.value) == 0, f"{phase}: unused output data not zero"
    assert int(dut.uio_oe.value) == 0, f"{phase}: bidirectional driver enabled"


async def cycle(dut, expected, previous=None):
    dut.clk.value = 0
    await Timer(5, unit="us")
    if previous is not None:
        check_pins(dut, previous, "before rising edge")
    dut.clk.value = 1
    await Timer(5, unit="us")
    check_pins(dut, expected, "after rising edge")


async def initialize(dut):
    dut.clk.value = 0
    dut.rst_n.value = 0
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    await cycle(dut, 0)
    await cycle(dut, 0, previous=0)


@cocotb.test()
async def test_count_and_wraparound(dut):
    await initialize(dut)
    dut.rst_n.value = 1
    for edge in range(1, 258):
        # These inputs are intentionally unused by the smoke-test circuit.
        dut.ui_in.value = edge % 256
        dut.uio_in.value = 255 - edge % 256
        dut.ena.value = edge % 2
        await cycle(dut, edge % 256, previous=(edge - 1) % 256)
    dut._log.info("Checked output sequence 1..255, 0, 1; falling edges hold")


@cocotb.test()
async def test_synchronous_reset_and_restart(dut):
    await initialize(dut)
    dut.rst_n.value = 1
    for expected in range(1, 8):
        await cycle(dut, expected, previous=expected - 1)

    dut.clk.value = 0
    dut.rst_n.value = 0
    await Timer(5, unit="us")
    check_pins(dut, 7, "reset asserted without rising edge")
    await cycle(dut, 0, previous=7)
    await cycle(dut, 0, previous=0)
    dut.rst_n.value = 1
    await cycle(dut, 1, previous=0)
    await cycle(dut, 2, previous=1)
    dut._log.info("Checked synchronous reset while counting, reset hold and restart")
