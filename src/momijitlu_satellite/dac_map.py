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
    OFFSET = "offset"

class DacCh(NamedTuple):
    addr: int
    ch: int

DAC_MAP: dict[tuple[DacTarget, int], DacCh] = {
    (DacTarget.TRIGGER, 0): DacCh(0x60, 3),
    (DacTarget.TRIGGER, 1): DacCh(0x60, 0),
    (DacTarget.TRIGGER, 2): DacCh(0x61, 3),
    (DacTarget.TRIGGER, 3): DacCh(0x61, 0),
    (DacTarget.BUSY, 0): DacCh(0x62, 0),
    (DacTarget.BUSY, 1): DacCh(0x62, 1),
    (DacTarget.BUSY, 2): DacCh(0x62, 2),
    (DacTarget.BUSY, 3): DacCh(0x62, 3),
    (DacTarget.BUSY, 4): DacCh(0x63, 3),
    (DacTarget.PMT_GAIN, 0): DacCh(0x60, 2),
    (DacTarget.PMT_GAIN, 1): DacCh(0x60, 1),
    (DacTarget.PMT_GAIN, 2): DacCh(0x61, 2),
    (DacTarget.PMT_GAIN, 3): DacCh(0x61, 1),
    (DacTarget.OFFSET, 1): DacCh(0x63, 1),
}