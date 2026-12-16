import tempfile
import unittest
from pathlib import Path

from legion.catalog import ALL_ROLE_INDEX
from legion import quadrillion_space_v3 as space
import test_simulator_fault_campaign as lifecycle_campaign


class QuintillionScenarioTests(unittest.TestCase):
    def test_boundaries_and_legacy_mapping(self):
        self.assertEqual(space.CAPACITY, 10**20)
        self.assertEqual(space.decode(0), (0,)*7)
        self.assertEqual(space.decode(space.CAPACITY-1), (999,99,999,999,999,999,999))
        for campaign in range(1000):
            for offset in (0, space.base.CAPACITY-1):
                address = campaign * space.base.CAPACITY + offset
                self.assertEqual(space.encode(space.decode(address)), address)
        old = space.base.task(123)
        new = space.task(999 * space.base.CAPACITY + 123)
        self.assertEqual(new["v2_fixture_sha256"], old["fixture_sha256"])
        self.assertEqual(new["role"], old["role"])
        self.assertEqual(new, space.task(new["address"]))

    def test_invalid_inputs(self):
        for address in (-1, space.CAPACITY, True, None, "1", 1.5):
            with self.assertRaises(ValueError):
                space.decode(address)
        for coords in ((1000,0,0,0,0,0,0), (True,0,0,0,0,0,0), (0,)*6):
            with self.assertRaises(ValueError):
                space.encode(coords)
        for count in (0, 101, True):
            with self.assertRaises(ValueError):
                space.verify_sample(count)

    def test_stratified_sample(self):
        report = space.verify_sample()
        self.assertEqual(report["generated_and_checked"], 100000)
        self.assertEqual(report["campaigns_covered"], 1000)
        self.assertEqual(report["roles_covered"], len(ALL_ROLE_INDEX))
        self.assertEqual(report["fault_labels_covered"], 10)
        self.assertEqual(report["model_tasks_executed"], 0)
        self.assertEqual(report["external_effects"], 0)

    def test_each_campaign_executes_existing_lifecycle_fault(self):
        roles = sorted(ALL_ROLE_INDEX)
        harness = lifecycle_campaign.CrossRoleFaultCampaign()
        for campaign in range(1000):
            role_slot = (campaign // 10 + campaign % 10) % len(roles)
            address = space.encode((campaign, 0, 0, 0, role_slot, 0, 0))
            record = space.task(address)
            fault = record["campaign"]["fault"]
            actual = "allowed_control" if fault == "nominal" else fault
            self.assertIn(actual, lifecycle_campaign.FAULTS)
            with self.subTest(campaign=campaign, role=record["role"], fault=fault):
                with tempfile.TemporaryDirectory() as tmp:
                    harness.run_case(record["role"], actual, Path(tmp) / "campaign.sqlite")


if __name__ == "__main__":
    unittest.main()
