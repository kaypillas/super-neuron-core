"""Standalone frozen Phase 2A Super Neuron scalar core."""

from .neuron import Phase2AReferenceNeuron, SuperNeuron
from .state import NeuronOutput, NeuronState
from .step import neuron_step, neuron_step_batch

__all__ = [
    "NeuronState",
    "NeuronOutput",
    "Phase2AReferenceNeuron",
    "SuperNeuron",
    "neuron_step",
    "neuron_step_batch",
]

__version__ = "1.0.0"
