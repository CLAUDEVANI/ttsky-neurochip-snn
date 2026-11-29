import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles

@cocotb.test()
async def test_neurochip_snn_aer(dut):
    dut._log.info("Iniciando teste oficial Tiny Tapeout — NeuroChip SNN")

    clock = Clock(dut.clk, 20, unit="ns")  # 50 MHz
    cocotb.start_soon(clock.start())

    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 2)

    spikes = 0
    for ciclo in range(80):
        addr = (ciclo // 4) & 1
        dut.ui_in.value = (addr << 2) | (1 << 1) | 1
        await ClockCycles(dut.clk, 1)
        uo = int(dut.uo_out.value)
        if uo & 0x01:
            spikes += 1

    uo_final = int(dut.uo_out.value)
    assert (uo_final >> 7) & 1 == 1, f"core_en (uo_out[7]) inativo: uo_out=0x{uo_final:02x}"
    assert spikes > 0, f"Nenhum spike AER detectado em 80 ciclos (uo_out=0x{uo_final:02x})"
    dut._log.info(f"PASS: {spikes} spikes AER validados (uo_out=0x{uo_final:02x})")
