"""
SPDX-FileCopyrightText: 2025 DESY and the Constellation authors
SPDX-License-Identifier: EUPL-1.2
"""

from enum import StrEnum
from typing import NamedTuple

class DacTarget(StrEnum):
    TRIGGER = "trigger"
    BUSY = "busy"
    PMT_GAIN = "pmt_gain"

class DacCh(NamedTuple):
    addr: int
    ch: int

DAC_MAP: dict[tuple[DacTarget, int], DacCh] = {
    (DacTarget.Trigger, 0): DacCh(0x60, 0),
    
}