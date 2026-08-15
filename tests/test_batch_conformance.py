import unittest

from super_neuron_core import SuperNeuron, neuron_step, neuron_step_batch


class BatchConformanceTests(unittest.TestCase):
    def test_batch_matches_independent_scalar_steps(self):
        neuron = SuperNeuron.reference()
        states = [neuron.initial_state() for _ in range(4)]
        currents = [0.0, 2.0, 6.0, 60.0]
        batch_states, batch_outputs = neuron_step_batch(states, currents)
        scalar = [
            neuron_step(state, current) for state, current in zip(states, currents)
        ]
        self.assertEqual(batch_states, tuple(item[0] for item in scalar))
        self.assertEqual(batch_outputs, tuple(item[1] for item in scalar))

    def test_batch_length_mismatch_is_rejected(self):
        state = SuperNeuron.reference().initial_state()
        with self.assertRaises(ValueError):
            neuron_step_batch([state], [])

    def test_empty_batch_is_deterministic(self):
        self.assertEqual(neuron_step_batch([], []), ((), ()))


if __name__ == "__main__":
    unittest.main()
