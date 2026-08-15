"""Object-oriented façade for the frozen reference neuron."""

from __future__ import annotations

from .dynamics import initial_state
from .state import NeuronOutput, NeuronState
from .step import REFERENCE_DT_MS, neuron_step


class Phase2AReferenceNeuron:
    """The package's immutable-parameter Phase 2A reference neuron."""

    model_family = "super-neuron"
    reference_model = "phase2a"
    integration = "rk4"
    dt_ms = REFERENCE_DT_MS
    semantic_version = "1.0.0"
    parameter_profile = "phase2a_frozen_reference"

    def initial_state(self) -> NeuronState:
        return initial_state()

    def step(
        self,
        state: NeuronState,
        input_current_mA_per_cm2: float,
        dt_ms: float = REFERENCE_DT_MS,
    ) -> tuple[NeuronState, NeuronOutput]:
        return neuron_step(state, input_current_mA_per_cm2, dt_ms)


class SuperNeuron:
    """Public factory namespace for the frozen scalar reference."""

    @staticmethod
    def reference() -> Phase2AReferenceNeuron:
        return Phase2AReferenceNeuron()
