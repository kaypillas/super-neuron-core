import unittest

from super_neuron_core import SuperNeuron
from super_neuron_core.serialization import (
    IDENTITY,
    deserialize_output,
    deserialize_state,
    serialize_output_json,
    serialize_state,
    serialize_state_json,
)


class SerializationTests(unittest.TestCase):
    def test_state_round_trip_is_deterministic_and_identity_bearing(self):
        state = SuperNeuron.reference().initial_state()
        payload = serialize_state(state)
        self.assertEqual(
            payload, {**IDENTITY, "kind": "state", "state": payload["state"]}
        )
        self.assertEqual(deserialize_state(payload), state)
        self.assertEqual(serialize_state_json(state), serialize_state_json(state))

    def test_output_round_trip(self):
        _, output = SuperNeuron.reference().step(
            SuperNeuron.reference().initial_state(), 60.0
        )
        self.assertEqual(deserialize_output(serialize_output_json(output)), output)

    def test_identity_and_schema_mismatches_are_rejected(self):
        payload = serialize_state(SuperNeuron.reference().initial_state())
        for key, value in (("model_family", "other"), ("schema_version", "old")):
            invalid = dict(payload)
            invalid[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                deserialize_state(invalid)

    def test_kind_mismatch_is_rejected(self):
        payload = serialize_state(SuperNeuron.reference().initial_state())
        with self.assertRaises(ValueError):
            deserialize_output(payload)


if __name__ == "__main__":
    unittest.main()
