# super-neuron-core

`super-neuron-core` is a standalone, dependency-free Python distribution of
the frozen Phase 2A scalar neuron semantics. It is separate from both the
research repository and the existing `superNeuron` runtime.

## Usage

```python
from super_neuron_core import SuperNeuron

neuron = SuperNeuron.reference()
state = neuron.initial_state()
state, output = neuron.step(
    state=state,
    input_current_mA_per_cm2=6.0,
    dt_ms=0.025,
)
print(state.v_mV, output.spike, output.threshold_crossing)
```

The functional API is equivalent:

```python
from super_neuron_core import neuron_step, neuron_step_batch

state, output = neuron_step(state, 6.0, dt_ms=0.025)
states, outputs = neuron_step_batch([state], [6.0], dt_ms=0.025)
```

Only the frozen Phase 2A parameters and `dt_ms=0.025` are exposed. The
threshold is 0 mV and an output is true only for an upward crossing from below
0 mV to at least 0 mV during a step. There is no reset, refractory suppression,
plasticity, routing, network behavior, parameter fitting, or adapter layer.

The batch API intentionally uses deterministic scalar-semantics iteration; it
does not claim vectorized performance.

The supported public-surface and identity rules are documented in
[`INTEROPERABILITY.md`](INTEROPERABILITY.md). The package includes a `py.typed`
marker for static type-checking consumers.

## Package boundary

This package imports no `bio-neuron`, `superNeuron`, NumPy, Torch, JAX, Brian2,
or NEST code. Version 1.0.0 is build-and-verify only. Runtime replacement,
optimization, publication, and biological-validity claims are outside this
release boundary.

The current tree is a publication-readiness candidate only. The package is
licensed under Apache-2.0; external evidence retention and any public upload
remain release gates.

For a reproducible local dry-run after installing the build tool, use
`python tools/build_release.py --outdir <output-directory> --epoch 1760000000`.
The helper normalizes source-archive metadata; it does not upload or publish
anything.
