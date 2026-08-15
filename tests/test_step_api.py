import unittest

from super_neuron_core import SuperNeuron, neuron_step


class StepApiTests(unittest.TestCase):
    def test_functional_and_object_api_are_equivalent(self):
        neuron = SuperNeuron.reference()
        state = neuron.initial_state()
        self.assertEqual(neuron.step(state, 6.0), neuron_step(state, 6.0))

    def test_only_reference_timestep_is_accepted(self):
        neuron = SuperNeuron.reference()
        with self.assertRaises(ValueError):
            neuron.step(neuron.initial_state(), 0.0, dt_ms=0.05)
        with self.assertRaises(ValueError):
            neuron_step(neuron.initial_state(), 0.0, dt_ms=0.024999)

    def test_state_is_immutable(self):
        state = SuperNeuron.reference().initial_state()
        with self.assertRaises((AttributeError, TypeError)):
            state.v_mV = -1.0


if __name__ == "__main__":
    unittest.main()
