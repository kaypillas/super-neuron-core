import json
import unittest
from dataclasses import asdict
from pathlib import Path

from super_neuron_core import SuperNeuron


FIXTURE = Path(__file__).parent / "fixtures" / "phase2a_reference.json"


class ReferenceSemanticsTests(unittest.TestCase):
    def test_initial_state_matches_frozen_fixture(self):
        expected = json.loads(FIXTURE.read_text())["initial_state"]
        self.assertEqual(asdict(SuperNeuron.reference().initial_state()), expected)

    def test_one_step_reference_values(self):
        neuron = SuperNeuron.reference()
        expected = json.loads(FIXTURE.read_text())["one_step_voltage_mV"]
        for current, voltage in expected.items():
            _, output = neuron.step(neuron.initial_state(), float(current))
            self.assertAlmostEqual(output.voltage_mV, voltage, places=12)

    def test_zero_subthreshold_spike_and_high_current_outputs(self):
        neuron = SuperNeuron.reference()
        for current in (0.0, 2.0, 6.0):
            _, output = neuron.step(neuron.initial_state(), current)
            self.assertFalse(output.spike)
            self.assertFalse(output.threshold_crossing)
        state = neuron.initial_state()
        for _ in range(200):
            state, output = neuron.step(state, 60.0)
            if output.spike:
                self.assertTrue(output.threshold_crossing)
                break
        else:
            self.fail("high current did not produce an upward 0 mV crossing")


if __name__ == "__main__":
    unittest.main()
