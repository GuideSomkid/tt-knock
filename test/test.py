# SPDX-FileCopyrightText: © 2026 GuideSomkid
# SPDX-License-Identifier: Apache-2.0

import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge


async def start(dut):
    cocotb.start_soon(Clock(dut.clk, 100, unit="ns").start())
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    await FallingEdge(dut.clk)
    assert dut.uo_out.value == 0
    dut.rst_n.value = 1


async def knock(dut, bits, heard, count):
    """Send bits one per clock; heard is the list of bits since reset."""
    for bit in bits:
        dut.ui_in.value = bit
        await FallingEdge(dut.clk)
        heard.append(bit)
        opened = int(heard[-3:] == [1, 0, 1])
        count = (count + opened) % 16
        assert dut.uo_out.value == count * 16 + opened, f"after {heard[-6:]}"
    return count


@cocotb.test()
async def test_knock(dut):
    await start(dut)
    # 1-0-1 opens, the next 0-1 reuses the last 1 and opens again
    count = await knock(dut, [1, 0, 1, 0, 1, 1, 0, 0, 1], [], 0)
    assert count == 2


@cocotb.test()
async def test_random_and_wrap(dut):
    await start(dut)
    rng = random.Random(1)
    await knock(dut, [1, 0] * 20 + [rng.randint(0, 1) for _ in range(300)], [], 0)


@cocotb.test()
async def test_reset_midway(dut):
    await start(dut)
    await knock(dut, [1, 0, 1, 1, 0], [], 0)
    dut.rst_n.value = 0
    await FallingEdge(dut.clk)
    assert dut.uo_out.value == 0
    dut.rst_n.value = 1
    # the 1-0 heard before reset must be forgotten
    await knock(dut, [1, 0, 1], [], 0)


@cocotb.test()
async def test_unused_pins(dut):
    await start(dut)
    dut.ui_in.value = 0xFE
    dut.uio_in.value = 0xFF
    await ClockCycles(dut.clk, 5)
    await FallingEdge(dut.clk)
    assert dut.uo_out.value == 0
    assert dut.uio_out.value == 0
    assert dut.uio_oe.value == 0
