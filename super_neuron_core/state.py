"""Immutable public state and output values."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NeuronState:
    """The nine scalar state variables of the frozen Phase 2A model."""

    v_mV: float
    m_na: float
    h_na: float
    n_kv: float
    n_km: float
    m_ca: float
    h_ca: float
    n_kca: float
    cai_mM: float


@dataclass(frozen=True)
class NeuronOutput:
    """Observable result of one step.

    A threshold crossing is an upward crossing from below 0 mV to at least
    0 mV during the step.  The core has no reset or refractory behavior.
    """

    voltage_mV: float
    spike: bool
    threshold_crossing: bool
    threshold_mV: float = 0.0
