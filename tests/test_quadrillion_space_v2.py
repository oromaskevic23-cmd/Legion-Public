import hashlib
import json
import unittest

from legion.catalog import ALL_ROLE_INDEX
from legion.quadrillion_space import task as base_task
from legion.quadrillion_space_v2 import (
    CAPACITY, BASE_CAPACITY, PROFILE_COUNT, decode, encode, task,
    sample_addresses, verify_sample,
)


class ExpandedScenarioTests(unittest.TestCase):
    def test_capacity_and_profile_boundaries(self):
        self.assertEqual(CAPACITY, 10**17)
        self.assertEqual(decode(0), (0,)*6)
        self.assertEqual(decode(CAPACITY-1), (99,999,999,999,999,999))
        for profile in range(PROFILE_COUNT):
            for offset in (0, 1, BASE_CAPACITY-1):
                address = profile * BASE_CAPACITY + offset
                self.assertEqual(encode(decode(address)), address)

    def test_invalid_inputs(self):
        for address in (-1, CAPACITY, True, None, 1.0, "1"):
            with self.assertRaises(ValueError):
                decode(address)
        for coords in ((100,0,0,0,0,0), (True,0,0,0,0,0), (0,0,0,0,0,1000), (0,)*5):
            with self.assertRaises(ValueError):
                encode(coords)
        for count in (0, 1001, True, -1):
            with self.assertRaises(ValueError):
                list(sample_addresses(count))

    def test_legacy_binding_and_profile_distinction(self):
        base = 123456789012345
        original = base_task(base)
        records = [task(i*BASE_CAPACITY+base) for i in range(PROFILE_COUNT)]
        self.assertEqual(len({r["fixture_sha256"] for r in records}), PROFILE_COUNT)
        self.assertEqual({r["base_fixture_sha256"] for r in records}, {original["fixture_sha256"]})
        for record in records:
            self.assertEqual(record["tenant_id"], original["tenant_id"])
            self.assertEqual(record["mission_id"], original["mission_id"])
            self.assertEqual(record["role"], original["role"])
            self.assertIs(record["execution_authorized"], False)
            self.assertIs(record["production_authorized"], False)
            self.assertEqual(record["external_effects"], 0)
            self.assertEqual(record, task(record["address"]))
            expected = record.pop("fixture_sha256")
            raw = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
            self.assertEqual(expected, hashlib.sha256(raw.encode()).hexdigest())

    def test_stratified_100000_sample(self):
        report = verify_sample()
        self.assertEqual(report["generated_and_checked"], 100000)
        self.assertEqual(report["profiles_covered"], PROFILE_COUNT)
        self.assertEqual(report["roles_covered"], len(ALL_ROLE_INDEX))
        self.assertEqual(report["model_tasks_executed"], 0)
        self.assertEqual(report["external_effects"], 0)


if __name__ == "__main__":
    unittest.main()
