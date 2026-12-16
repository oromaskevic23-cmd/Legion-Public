import hashlib
import json
import unittest

from legion.catalog import ALL_ROLE_INDEX
from legion.quadrillion_space import (CAPACITY, AXES, decode, encode, task,
                                     sample_addresses, verify_sample)


class QuadrillionAddressTests(unittest.TestCase):
    def test_capacity_and_boundaries(self):
        self.assertEqual(CAPACITY, 10**15)
        self.assertEqual(decode(0), (0,)*5)
        self.assertEqual(decode(CAPACITY-1), (999,)*5)
        for address in (0, 999, 1000, 10**12, CAPACITY-1):
            self.assertEqual(encode(decode(address)), address)

    def test_invalid_addresses_and_coordinates(self):
        for address in (-1, CAPACITY, True, 1.5, "1", None):
            with self.subTest(address=address):
                with self.assertRaises(ValueError):
                    decode(address)
        for coordinates in ((0,)*4, (0,0,0,0,1000), (True,0,0,0,0), [0]*5):
            with self.assertRaises(ValueError):
                encode(coordinates)
        for count in (0, -1, 100001, True):
            with self.assertRaises(ValueError):
                list(sample_addresses(count))

    def test_role_coverage(self):
        roles = {task(encode((0,0,i,0,0)))["role"] for i in range(1000)}
        self.assertEqual(roles, set(ALL_ROLE_INDEX))

    def test_deterministic_fixture_digest_and_no_authority(self):
        record = task(123456789012345)
        self.assertEqual(record, task(123456789012345))
        self.assertNotEqual(record["fixture_sha256"], task(123456789012346)["fixture_sha256"])
        expected = record.pop("fixture_sha256")
        raw = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
        self.assertEqual(expected, hashlib.sha256(raw.encode()).hexdigest())
        self.assertEqual(tuple(record["coordinates"]), AXES)
        self.assertIs(record["execution_authorized"], False)
        self.assertIs(record["production_authorized"], False)
        self.assertEqual(record["external_effects"], 0)

    def test_bounded_sample_100000(self):
        report = verify_sample()
        self.assertEqual(report["generated_and_checked"], 100000)
        self.assertEqual(report["address_capacity"], 10**15)
        self.assertEqual(report["roles_covered"], len(ALL_ROLE_INDEX))
        self.assertEqual(report["model_tasks_executed"], 0)
        self.assertEqual(report["external_effects"], 0)


if __name__ == "__main__":
    unittest.main()
