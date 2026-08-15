"""Deterministic scalar and batch step interfaces."""

from __future__ import annotations

from collections.abc import Iterable

from .dynamics import REFERENCE_PARAMETERS, rk4_step
from .state import NeuronOutput, NeuronState

REFERENCE_DT_MS = 0.025
THRESHOLD_MV = 0.0


def _validate_dt(dt_ms: float) -> None:
    if dt_ms != REFERENCE_DT_MS:
        raise ValueError("Phase 2A reference API requires dt_ms=0.025")


def neuron_step(
    state: NeuronState,
    input_current_mA_per_cm2: float,
    dt_ms: float = REFERENCE_DT_MS,
) -> tuple[NeuronState, NeuronOutput]:
    """Advance one immutable state by one frozen Phase 2A RK4 step."""

    _validate_dt(dt_ms)
    next_state = rk4_step(state, input_current_mA_per_cm2, REFERENCE_PARAMETERS)
    crossing = state.v_mV < THRESHOLD_MV <= next_state.v_mV
    return next_state, NeuronOutput(
        voltage_mV=next_state.v_mV,
        spike=crossing,
        threshold_crossing=crossing,
        threshold_mV=THRESHOLD_MV,
    )


def neuron_step_batch(
    states: Iterable[NeuronState],
    input_currents_mA_per_cm2: Iterable[float],
    dt_ms: float = REFERENCE_DT_MS,
) -> tuple[tuple[NeuronState, ...], tuple[NeuronOutput, ...]]:
    """Apply scalar semantics independently to corresponding state/current pairs."""

    _validate_dt(dt_ms)
    state_values = tuple(states)
    current_values = tuple(input_currents_mA_per_cm2)
    if len(state_values) != len(current_values):
        raise ValueError("states and input currents must have equal lengths")
    results = tuple(
        neuron_step(state, current, dt_ms)
        for state, current in zip(state_values, current_values)
    )
    return tuple(item[0] for item in results), tuple(item[1] for item in results)
