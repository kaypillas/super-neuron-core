# Interoperability Contract

This document defines the stable scalar boundary for `super-neuron-core` 1.0.

## Identity

```text
distribution:     super-neuron-core
import root:      super_neuron_core
semantic version: 1.0.0
model family:     super-neuron
reference model:  phase2a
integration:      rk4
dt_ms:            0.025
parameters:       phase2a_frozen_reference
```

## Public symbols

The supported imports are `NeuronState`, `NeuronOutput`,
`Phase2AReferenceNeuron`, `SuperNeuron`, `neuron_step`, and
`neuron_step_batch` from `super_neuron_core`.

`Phase2AReferenceNeuron` is the explicit scientific reference identity.
`SuperNeuron.reference()` is the convenience factory and must resolve to that
same frozen reference contract in version 1.x.

`NeuronState` is immutable and contains exactly the nine Phase 2A scalar state
fields. `NeuronOutput` contains the voltage, spike flag, threshold-crossing
flag, and fixed 0 mV threshold. A crossing is upward only: the prior voltage
must be below 0 mV and the new voltage must be at least 0 mV.

The public reference step rejects every timestep except `0.025` ms. Batch
execution is defined as independent deterministic scalar calls and makes no
vectorized-performance promise.

## Exclusions

The contract does not include network routing, queues, synapses, populations,
reset/refractory behavior, plasticity, parameter fitting, framework adapters,
or a runtime replacement for `superNeuron`.
