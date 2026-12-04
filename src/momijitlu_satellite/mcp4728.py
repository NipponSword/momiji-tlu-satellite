"""
SPDX-FileCopyrightText: 2025 DESY and the Constellation authors
SPDX-License-Identifier: EUPL-1.2
"""

import time
from dataclasses import dataclass
from enum import IntEnum

from .i2c import I2cBus

N_CH_DAC = 4
N_STEPS = 4096            # 12 bit
MAX_VALUE = N_STEPS - 1   # 4095
V_REF = 5.5               # [V] VDD (Vref = VDD)
EEPROM_TIMEOUT = 0.1      # [s]


class Vref(IntEnum):
    VDD = 0
    INTERNAL = 1


@dataclass(frozen=True)
class ChannelState:
    """One 3-byte block of the MCP4728 read-back."""
    value: int
    vref: Vref
    gain2: bool
    ready: bool  # False while an EEPROM write is in progress

    @classmethod
    def from_bytes(cls, b0: int, b1: int, b2: int) -> "ChannelState":
        return cls(
            value=(b1 & 0x0F) << 8 | b2,
            vref=Vref(b1 >> 7 & 1),
            gain2=bool(b1 >> 4 & 1),
            ready=bool(b0 >> 7 & 1),
        )


class Mcp4728:
    def __init__(self, bus: I2cBus, addr: int) -> None:
        self.bus = bus
        self.addr = addr

    def read(self) -> list[tuple[ChannelState, ChannelState]]:
        """Return (output register, EEPROM) for ch A..D."""
        raw = self.bus.read(self.addr, 6 * N_CH_DAC)
        return [
            (ChannelState.from_bytes(*raw[i:i + 3]),
             ChannelState.from_bytes(*raw[i + 3:i + 6]))
            for i in range(0, len(raw), 6)
        ]

    def write(self, ch: int, value: int, vref: Vref = Vref.VDD,
              gain2: bool = False, eeprom: bool = False) -> ChannelState:
        """Write one channel without reading back. Returns the expected state."""
        if not 0 <= ch < N_CH_DAC:
            raise ValueError(f"MCP4728 ch {ch} does not exist")
        if not 0 <= value <= MAX_VALUE:
            raise ValueError(f"MCP4728 value {value} out of range (0 ... {MAX_VALUE})")

        cmd = (0x58 if eeprom else 0x40) | ch << 1
        hi = vref << 7 | int(gain2) << 4 | value >> 8
        self.bus.write(self.addr, bytes([cmd, hi, value & 0xFF]))
        return ChannelState(value, vref, gain2, ready=True)

    def verify(self, expected: dict[int, ChannelState], eeprom: bool = False) -> None:
        """Read back once and compare all given channels."""
        states = self._wait_ready()
        for ch, exp in expected.items():
            output, stored = states[ch]
            for got in (output, stored) if eeprom else (output,):
                if got != exp:
                    raise RuntimeError(f"MCP4728 0x{self.addr:02X} ch {ch}: wrote {exp}, read {got}")

    def set(self, ch: int, value: int, eeprom: bool = False, **kwargs) -> None:
        """Write one channel and verify it (convenience)."""
        self.verify({ch: self.write(ch, value, eeprom=eeprom, **kwargs)}, eeprom=eeprom)

    def _wait_ready(self) -> list[tuple[ChannelState, ChannelState]]:
        """Read back until no EEPROM write is in progress."""
        deadline = time.monotonic() + EEPROM_TIMEOUT
        while True:
            states = self.read()
            if all(out.ready for out, _ in states):
                return states
            if time.monotonic() > deadline:
                raise TimeoutError(f"MCP4728 0x{self.addr:02X}: EEPROM write did not finish")


def v2dac(volt: float, v_ref: float = V_REF) -> int:
    """Voltage [V] -> DAC code (Vout = Vref * code / 4096)."""
    code = round(volt / v_ref * N_STEPS)
    if not 0 <= code <= MAX_VALUE:
        raise ValueError(f"{volt} V is out of DAC range (0 ... {dac2v(MAX_VALUE, v_ref):.3f} V)")
    return code


def dac2v(code: int, v_ref: float = V_REF) -> float:
    """DAC code -> voltage [V]."""
    return code / N_STEPS * v_ref