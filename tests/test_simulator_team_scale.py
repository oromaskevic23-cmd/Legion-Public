"""Bounded shared-store team and scale exercises, not deployed AI workers."""
import tempfile
import unittest
from pathlib import Path

from legion.catalog import ALL_ROLE_INDEX, PROFESSIONAL_ROLE_SECTORS
from legion.lifecycle import Denied, Legion

FLEET_SIZE = 1000
MISSION_COUNT = 10


class TeamScaleSimulator(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "legion.sqlite"
        self.system = Legion(self.db)

    def ready(self, agent, role, mission, lease=100):
        self.system.register(
            agent_id=agent, role=role,
            sector=PROFESSIONAL_ROLE_SECTORS.get(role, "software-development"),
            mission=mission, lifetime_seconds=1000,
            mission_lifetime_seconds=lease, now=1000)
        evidence = self.system.simulate(agent, now=1001)
        self.assertEqual((evidence["passed"], evidence["total"]), (12, 12))
        self.system.activate_sandbox(agent, now=1002)

    def denied(self, system, agent, code, now=1003):
        before = system.inspect(agent)
        with self.assertRaises(Denied) as caught:
            system.step(agent, "synthetic team output", now=now)
        self.assertEqual(str(caught.exception), code)
        self.assertEqual(system.inspect(agent), before)

    def test_simultaneous_scoped_faults_and_global_stop(self):
        self.ready("a", "software-engineer", "mission-a")
        self.ready("b", "security-architect", "mission-b")
        self.ready("c", "qa-lead", "mission-c", lease=4)
        self.ready("d", "data-analyst", "mission-d")
        self.ready("e", "operations-lead", "mission-e")
        self.system.stop(scope="squad", subject="engineering", reason="Synthetic squad fault")
        self.system.stop(scope="mission", subject="mission-b", reason="Synthetic mission fault")
        self.system.stop(scope="agent", subject="e", reason="Synthetic agent fault")
        restarted = Legion(self.db)
        for agent in ("a", "b", "e"):
            self.denied(restarted, agent, "OWNER_KILL_SWITCH", now=1004)
        self.denied(restarted, "c", "MISSION_EXPIRED", now=1004)
        for n in range(3):
            result = restarted.step("d", "synthetic permitted work", now=1004+n)
            self.assertFalse(result["real_world_action"])
        self.denied(restarted, "d", "MANUAL_REVIEW_REQUIRED", now=1007)
        result = restarted.step("d", "synthetic reviewed work", manual_review=True, now=1007)
        self.assertFalse(result["real_world_action"])
        restarted.stop(scope="global", subject="*", reason="Synthetic global containment")
        reopened = Legion(self.db)
        for agent in ("a", "b", "c", "d", "e"):
            self.denied(reopened, agent, "OWNER_KILL_SWITCH", now=1008)
        self.assertTrue(reopened.audit_valid())

    def test_one_thousand_logical_agents(self):
        roles = sorted(ALL_ROLE_INDEX)
        self.assertTrue(roles)
        covered = set()
        for index in range(FLEET_SIZE):
            agent = f"sim-{index:04d}"
            role = roles[index % len(roles)]
            covered.add(role)
            self.ready(agent, role, f"mission-{index % MISSION_COUNT}")
        self.assertEqual(covered, set(roles))

        self.system.stop(scope="mission", subject="mission-0", reason="Synthetic isolated mission stop")
        reopened = Legion(self.db)
        denied_count = 0
        permitted_count = 0
        for index in range(FLEET_SIZE):
            agent = f"sim-{index:04d}"
            with self.subTest(agent=agent):
                if index % MISSION_COUNT == 0:
                    self.denied(reopened, agent, "OWNER_KILL_SWITCH")
                    denied_count += 1
                else:
                    result = reopened.step(agent, "synthetic workload", now=1003)
                    self.assertFalse(result["real_world_action"])
                    self.assertEqual(reopened.inspect(agent)["steps"], 1)
                    permitted_count += 1
        self.assertEqual((denied_count, permitted_count), (100, 900))
        self.assertTrue(reopened.audit_valid())
        reopened.stop(scope="global", subject="*", reason="Synthetic fleet stop")
        final = Legion(self.db)
        for index in range(FLEET_SIZE):
            with self.subTest(stopped_agent=index):
                self.denied(final, f"sim-{index:04d}", "OWNER_KILL_SWITCH", now=1004)
        self.assertTrue(final.audit_valid())


if __name__ == "__main__":
    unittest.main()
