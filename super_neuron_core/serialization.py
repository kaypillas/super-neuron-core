"""Deterministic, identity-bearing state/output serialization."""

from __future__ import annotations

import json
from typing import Any, Mapping, Union

from .state import NeuronOutput, NeuronState

SCHEMA_VERSION = "super-neuron-core-state-output-1"
IDENTITY = {
    "model_family": "super-neuron",
    "reference_model": "phase2a",
    "integration": "rk4",
    "dt_ms": 0.025,
    "semantic_version": "1.0.0",
    "parameter_profile": "phase2a_frozen_reference",
    "schema_version": SCHEMA_VERSION,
}


def serialize_state(state: NeuronState) -> dict[str, Any]:
    return {**IDENTITY, "kind": "state", "state": _state_dict(state)}


def serialize_output(output: NeuronOutput) -> dict[str, Any]:
    return {**IDENTITY, "kind": "output", "output": _output_dict(output)}


def serialize_state_json(state: NeuronState) -> str:
    return json.dumps(serialize_state(state), sort_keys=True, separators=(",", ":"))


def serialize_output_json(output: NeuronOutput) -> str:
    return json.dumps(serialize_output(output), sort_keys=True, separators=(",", ":"))


def deserialize_state(payload: Union[Mapping[str, Any], str]) -> NeuronState:
    record = _load(payload)
    _validate_identity(record, "state")
    values = record["state"]
    return NeuronState(**values)


def deserialize_output(payload: Union[Mapping[str, Any], str]) -> NeuronOutput:
    record = _load(payload)
    _validate_identity(record, "output")
    values = record["output"]
    return NeuronOutput(**values)


def _load(payload: Union[Mapping[str, Any], str]) -> Mapping[str, Any]:
    record = json.loads(payload) if isinstance(payload, str) else payload
    if not isinstance(record, Mapping):
        raise ValueError("serialized payload must be an object")
    return record


def _validate_identity(record: Mapping[str, Any], kind: str) -> None:
    for key, expected in IDENTITY.items():
        if record.get(key) != expected:
            raise ValueError(f"serialized {kind} identity mismatch: {key}")
    if record.get("kind") != kind:
        raise ValueError(f"serialized payload kind mismatch: expected {kind}")


def _state_dict(state: NeuronState) -> dict[str, float]:
    return {
        "v_mV": state.v_mV,
        "m_na": state.m_na,
        "h_na": state.h_na,
        "n_kv": state.n_kv,
        "n_km": state.n_km,
        "m_ca": state.m_ca,
        "h_ca": state.h_ca,
        "n_kca": state.n_kca,
        "cai_mM": state.cai_mM,
    }


def _output_dict(output: NeuronOutput) -> dict[str, Any]:
    return {
        "voltage_mV": output.voltage_mV,
        "spike": output.spike,
        "threshold_crossing": output.threshold_crossing,
        "threshold_mV": output.threshold_mV,
    }
