"""Cross-repository tests using real pinned VELION planner, synthetic registry."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from legion.lifecycle import Legion, Denied
from legion.velion_bridge import plan_professional_fixture
from velion_fabric import ModelDescriptor


class VelionBridgeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.system = Legion(Path(tmp.name) / "lab.sqlite")
        self.system.register(agent_id="nca-test", role="data-analyst",
                             sector="data-analysis", mission="mission-one",
                             lifetime_seconds=100, mission_lifetime_seconds=20, now=1000)
        self.model = ModelDescriptor(
            model_id="fixture-model", provider_id="fixture-provider",
            capabilities=("text:analyze",), allowed_data_classes=("PUBLIC_SYNTHETIC",),
            verified_digest="a"*64, local=True, healthy=True, supports_max=False,
            free_only=True, priority=1, context_tokens=4096, max_output_tokens=512)
        self.args = dict(agent_id="nca-test", mission_id="mission-one",
                         tenant_id="tenant-one", orchestrator_id="domain-one",
                         allowed_missions=frozenset({("tenant-one", "domain-one",
                                                       "mission-one", "nca-test")}),
                         models=(self.model,), synthetic_approval=True, now=1003)

    def ready(self):
        self.system.simulate("nca-test", now=1001)
        self.system.activate_sandbox("nca-test", now=1002)

    def plan(self, **changes):
        return plan_professional_fixture(self.system, **{**self.args, **changes})

    def deny(self, code, **changes):
        with self.assertRaises(Denied) as caught:
            self.plan(**changes)
        self.assertEqual(str(caught.exception), code)

    def test_real_planner_proposal_only(self):
        self.ready()
        before = self.system.inspect("nca-test")
        result = self.plan()
        self.assertEqual(result["velion_receipt"]["stage"], "ROUTE_PLAN_ONLY")
        self.assertEqual(result["velion_receipt"]["model_id"], "fixture-model")
        self.assertFalse(result["inference_performed"])
        self.assertFalse(result["production_authorized"])
        self.assertEqual(result["external_effects"], 0)
        self.assertEqual(self.system.inspect("nca-test"), before)
        self.assertTrue(self.system.audit_valid())

    def test_simulation_required(self):
        self.deny("SIMULATION_FIRST")

    def test_approval_required(self):
        self.ready()
        self.deny("SYNTHETIC_APPROVAL_REQUIRED", synthetic_approval=False)

    def test_cross_tenant_and_domain_and_mission_denied(self):
        self.ready()
        for key, value in (("tenant_id","tenant-two"), ("orchestrator_id","domain-two"),
                           ("mission_id","mission-two")):
            with self.subTest(key=key):
                self.deny("MISSION_ROUTE_DENIED", **{key:value})

    def test_expired_lease(self):
        self.ready()
        self.deny("MISSION_EXPIRED", now=1020)

    def test_stop_after_restart(self):
        self.ready()
        self.system.stop(scope="global", subject="*", reason="Synthetic stop")
        self.system = Legion(self.system.database)
        self.deny("OWNER_KILL_SWITCH")

    def test_missing_model(self):
        self.ready()
        self.deny("VELION_PLAN_DENIED", models=())

    def test_addressed_scenario_binding(self):
        from legion.catalog import ALL_ROLE_INDEX
        from legion.quadrillion_space import CAPACITY, encode
        role_slot = sorted(ALL_ROLE_INDEX).index("data-analyst")
        self.system.register(agent_id="nca-address", role="data-analyst",
                             sector="data-analysis", mission="synthetic-mission-000",
                             lifetime_seconds=100, mission_lifetime_seconds=20, now=1000)
        self.system.simulate("nca-address", now=1001)
        self.system.activate_sandbox("nca-address", now=1002)
        changes = dict(agent_id="nca-address", mission_id="synthetic-mission-000",
                       tenant_id="synthetic-org-000",
                       allowed_missions=frozenset({("synthetic-org-000", "domain-one",
                                                   "synthetic-mission-000", "nca-address")}))
        a = encode((0, 0, role_slot, 0, 0))
        b = encode((0, 0, role_slot, 1, 0))
        first = self.plan(**changes, scenario_address=a)
        second = self.plan(**changes, scenario_address=b)
        self.assertNotEqual(first["velion_receipt"]["input_sha256"],
                            second["velion_receipt"]["input_sha256"])
        self.assertFalse(first["production_authorized"])
        self.deny("SCENARIO_BINDING_DENIED", **changes,
                  scenario_address=encode((1, 0, role_slot, 0, 0)))
        self.deny("SCENARIO_ADDRESS_DENIED", **changes, scenario_address=CAPACITY)
        from legion.quadrillion_space_v2 import BASE_CAPACITY, CAPACITY as EXPANDED_CAPACITY
        expanded = 99 * BASE_CAPACITY + a
        v2 = self.plan(**changes, scenario_address=expanded, scenario_version="v2")
        self.assertNotEqual(v2["velion_receipt"]["input_sha256"],
                            first["velion_receipt"]["input_sha256"])
        self.assertFalse(v2["production_authorized"])
        self.deny("SCENARIO_ADDRESS_DENIED", **changes, scenario_address=expanded)
        self.deny("SCENARIO_ADDRESS_DENIED", **changes, scenario_address=EXPANDED_CAPACITY,
                  scenario_version="v2")
        self.deny("SCENARIO_VERSION_DENIED", **changes, scenario_address=a,
                  scenario_version="v4")
        self.deny("SCENARIO_BINDING_DENIED", **changes,
                  scenario_address=99 * BASE_CAPACITY + encode((1, 0, role_slot, 0, 0)),
                  scenario_version="v2")
        from legion.quadrillion_space_v3 import CAPACITY as V3_CAPACITY
        high = 999 * EXPANDED_CAPACITY + expanded
        v3 = self.plan(**changes, scenario_address=high, scenario_version="v3")
        self.assertNotEqual(v3["velion_receipt"]["input_sha256"],
                            v2["velion_receipt"]["input_sha256"])
        self.assertFalse(v3["production_authorized"])
        self.deny("SCENARIO_ADDRESS_DENIED", **changes,
                  scenario_address=V3_CAPACITY, scenario_version="v3")
        self.system.stop(scope="global", subject="*", reason="Synthetic stop")
        self.deny("OWNER_KILL_SWITCH", **changes, scenario_address=a)
        self.deny("OWNER_KILL_SWITCH", **changes, scenario_address=high,
                  scenario_version="v3")
        self.deny("OWNER_KILL_SWITCH", **changes, scenario_address=expanded,
                  scenario_version="v2")

    def test_tampered_receipt(self):
        self.ready()
        with patch("legion.velion_bridge.plan_proposal", return_value={"stage":"EXECUTE"}):
            self.deny("VELION_RECEIPT_DENIED")


if __name__ == "__main__":
    unittest.main()
