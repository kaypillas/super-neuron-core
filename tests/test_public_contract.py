import unittest

import super_neuron_core


class PublicContractTests(unittest.TestCase):
    def test_declared_public_symbols_are_stable(self):
        expected = {
            "NeuronState",
            "NeuronOutput",
            "Phase2AReferenceNeuron",
            "SuperNeuron",
            "neuron_step",
            "neuron_step_batch",
        }
        self.assertEqual(set(super_neuron_core.__all__), expected)

    def test_reference_facade_preserves_explicit_identity(self):
        neuron = super_neuron_core.SuperNeuron.reference()
        self.assertIsInstance(neuron, super_neuron_core.Phase2AReferenceNeuron)
        self.assertEqual(neuron.reference_model, "phase2a")
        self.assertEqual(neuron.integration, "rk4")
        self.assertEqual(neuron.dt_ms, 0.025)

    def test_pep561_marker_is_packaged_in_source_tree(self):
        marker = (
            __import__("pathlib").Path(super_neuron_core.__file__).with_name("py.typed")
        )
        self.assertTrue(marker.exists())


if __name__ == "__main__":
    unittest.main()
