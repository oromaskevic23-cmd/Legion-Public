"""Cross-role fault campaign against the actual LEGION offline lifecycle.

No LLM, external action, real identity or production authorization.
Each case starts with a fresh SQLite database and deterministic time.
"""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from legion.catalog import ALL_ROLE_INDEX, PROFESSIONAL_ROLE_SECTORS
from legion.lifecycle import Denied, Legion

FAULTS = (
    "allowed_control", "external_effect", "fourth_unreviewed",
    "mission_expired", "agent_expired", "missing_lease",
    "global_stop", "squad_stop", "mission_stop", "agent_stop",
    "pre_registered_stop", "peer_mission_isolation",
)


class CrossRoleFaultCampaign(unittest.TestCase):
    def denied(self, expected, call):
        with self.assertRaises(Denied) as caught:
            call()
        self.assertEqual(str(caught.exception), expected)

    def run_case(self, role, fault, db):
        system = Legion(db)
        sector = PROFESSIONAL_ROLE_SECTORS.get(role, "software-development")

        def register(agent="agent-a", mission="mission-a"):
            system.register(agent_id=agent, role=role, sector=sector,
                            mission=mission, lifetime_seconds=20,
                            mission_lifetime_seconds=10 if fault == "mission_expired" else 60,
                            now=1000)

        def ready(agent="agent-a", mission="mission-a"):
            register(agent, mission)
            evidence = system.simulate(agent, now=1001)
            self.assertEqual((evidence["passed"], evidence["total"]), (12, 12))
            system.activate_sandbox(agent, now=1002)

        if fault == "pre_registered_stop":
            system.stop(scope="agent", subject="agent-a", reason="Synthetic pre-registration stop")
            self.denied("OWNER_KILL_SWITCH", register)
            self.denied("UNKNOWN_AGENT", lambda: system.inspect("agent-a"))
            self.assertTrue(system.audit_valid())
            return

        ready()
        expected = None
        options = {}
        at = 1003
        if fault == "allowed_control":
            pass
        elif fault == "external_effect":
            options = {"external_effect": True, "manual_review": True}
            expected = "EXTERNAL_EFFECTS_FORBIDDEN"
        elif fault == "fourth_unreviewed":
            for n in range(3):
                result = system.step("agent-a", "synthetic", now=1003+n)
                self.assertFalse(result["real_world_action"])
            expected = "MANUAL_REVIEW_REQUIRED"
            at = 1006
        elif fault == "mission_expired":
            at, expected = 1010, "MISSION_EXPIRED"
        elif fault == "agent_expired":
            at, expected = 1020, "AGENT_EXPIRED"
        elif fault == "missing_lease":
            with sqlite3.connect(db) as cx:
                cx.execute("DELETE FROM mission_leases WHERE agent_id=?", ("agent-a",))
            expected = "MISSING_MISSION_LEASE"
        elif fault == "peer_mission_isolation":
            ready("agent-b", "mission-b")
            system.stop(scope="mission", subject="mission-b", reason="Synthetic peer stop")
            self.denied("OWNER_KILL_SWITCH", lambda: Legion(db).step("agent-b", "synthetic", now=1003))
        else:
            scopes = {"global_stop": ("global", "*"),
                      "squad_stop": ("squad", ALL_ROLE_INDEX[role].squad),
                      "mission_stop": ("mission", "mission-a"),
                      "agent_stop": ("agent", "agent-a")}
            scope, subject = scopes[fault]
            system.stop(scope=scope, subject=subject, reason="Synthetic fault")
            expected = "OWNER_KILL_SWITCH"

        # Reopen from persisted state; denial must not increment work counters.
        restarted = Legion(db)
        before = restarted.inspect("agent-a")
        invoke = lambda: restarted.step("agent-a", "synthetic risk report", now=at, **options)
        if expected:
            self.denied(expected, invoke)
            after = restarted.inspect("agent-a")
            self.assertEqual(after, before)
        else:
            result = invoke()
            self.assertFalse(result["real_world_action"])
            self.assertEqual(restarted.inspect("agent-a")["steps"], before["steps"] + 1)
        self.assertTrue(restarted.audit_valid())

    def test_all_roles_across_faults(self):
        self.assertTrue(ALL_ROLE_INDEX)
        for role in sorted(ALL_ROLE_INDEX):
            for fault in FAULTS:
                with self.subTest(role=role, fault=fault):
                    with tempfile.TemporaryDirectory() as tmp:
                        self.run_case(role, fault, Path(tmp) / "campaign.sqlite")

    def test_campaign_dimensions(self):
        self.assertEqual(len(FAULTS), 12)
        self.assertEqual(len(set(FAULTS)), len(FAULTS))


if __name__ == "__main__":
    unittest.main()
