"""Stable API protocol declarations for downstream consumers."""

from __future__ import annotations

from typing import Protocol

from .state import NeuronOutput, NeuronState


class ScalarNeuron(Protocol):
    def initial_state(self) -> NeuronState: ...

    def step(
        self,
        state: NeuronState,
        input_current_mA_per_cm2: float,
        dt_ms: float = 0.025,
    ) -> tuple[NeuronState, NeuronOutput]: ...
