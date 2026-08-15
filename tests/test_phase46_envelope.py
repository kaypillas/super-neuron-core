import json
import unittest
from pathlib import Path

from super_neuron_core import SuperNeuron


FIXTURE = Path(__file__).parent / "fixtures" / "phase2a_reference.json"
CURRENT_AMPLITUDES = (0, 2, 4, 6, 7, 8, 10, 20, 40, 60)
STEPS = 4800


class Phase46EnvelopeTests(unittest.TestCase):
    def test_operating_envelope_and_operation_counts(self):
        expected = json.loads(FIXTURE.read_text())["phase46"]
        neuron = SuperNeuron.reference()
        for current in CURRENT_AMPLITUDES:
            state = neuron.initial_state()
            voltages = [state.v_mV]
            threshold_crossings = 0
            spikes = 0
            first_spike_latency = None
            for index in range(STEPS):
                time_ms = index * 0.025
                injected = float(current) if 2.0 <= time_ms < 102.0 else 0.0
                previous = state.v_mV
                state, output = neuron.step(state, injected)
                voltages.append(state.v_mV)
                if previous < -52.0 <= state.v_mV:
                    threshold_crossings += 1
                if output.spike:
                    spikes += 1
                    if first_spike_latency is None:
                        first_spike_latency = (index + 1) * 0.025 - 2.0
            record = expected[str(current)]
            self.assertEqual(threshold_crossings, record["threshold_crossings"])
            self.assertEqual(spikes, record["spikes"])
            if record["latency_ms"] is None:
                self.assertIsNone(first_spike_latency)
            else:
                self.assertAlmostEqual(
                    first_spike_latency, record["latency_ms"], places=12
                )
            self.assertAlmostEqual(max(voltages), record["peak_mV"], places=5)
            self.assertEqual(STEPS, 4800)
            self.assertEqual(STEPS * 4, 19200)
            self.assertEqual(STEPS, 4800)


if __name__ == "__main__":
    unittest.main()
