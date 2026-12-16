"""Bounded 10,000-record stress campaign, opt-in to preserve routine CI time.

Uses the actual offline lifecycle with sequential SQLite transactions.
No model execution, production authority, external effects or paid services.
"""
import hashlib
import json
import tempfile
import time
from pathlib import Path

from legion.catalog import ALL_ROLE_INDEX, PROFESSIONAL_ROLE_SECTORS
from legion.lifecycle import Denied, Legion

FLEET_SIZE = 10_000
MISSION_COUNT = 100


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def denied(system, agent):
    before = system.inspect(agent)
    try:
        system.step(agent, "synthetic fleet fixture", now=1003)
    except Denied as exc:
        require(str(exc) == "OWNER_KILL_SWITCH", "Unexpected denial")
    else:
        raise RuntimeError("STOP bypass")
    require(system.inspect(agent) == before, "Denied step mutated agent")


def run():
    started = time.monotonic()
    roles = sorted(ALL_ROLE_INDEX)
    require(bool(roles), "Empty catalog")
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "fleet.sqlite"
        system = Legion(db)
        covered = set()
        qualification_cases = 0
        for i in range(FLEET_SIZE):
            role = roles[i % len(roles)]
            agent = f"fleet-{i:05d}"
            system.register(agent_id=agent, role=role,
                            sector=PROFESSIONAL_ROLE_SECTORS.get(role, "software-development"),
                            mission=f"mission-{i % MISSION_COUNT:03d}",
                            lifetime_seconds=1000, mission_lifetime_seconds=100, now=1000)
            evidence = system.simulate(agent, now=1001)
            require(evidence["passed"] == evidence["total"] == 12, "Synthetic qualification failed")
            qualification_cases += evidence["passed"]
            system.activate_sandbox(agent, now=1002)
            covered.add(role)
        require(covered == set(roles), "Missing role coverage")
        system.stop(scope="mission", subject="mission-000", reason="Synthetic isolated fault")
        reopened = Legion(db)
        blocked = permitted = 0
        for i in range(FLEET_SIZE):
            agent = f"fleet-{i:05d}"
            if i % MISSION_COUNT == 0:
                denied(reopened, agent)
                blocked += 1
            else:
                result = reopened.step(agent, "synthetic fleet fixture", now=1003)
                require(result["real_world_action"] is False, "Unexpected effect")
                require(reopened.inspect(agent)["steps"] == 1, "Incorrect step counter")
                permitted += 1
        require((blocked, permitted) == (100, 9900), "Incorrect isolation totals")
        require(reopened.audit_valid(), "Local audit chain invalid")
        reopened.stop(scope="global", subject="*", reason="Synthetic fleet containment")
        final = Legion(db)
        stopped = 0
        for i in range(FLEET_SIZE):
            denied(final, f"fleet-{i:05d}")
            stopped += 1
        require(stopped == FLEET_SIZE, "Incomplete fleet containment")
        require(final.audit_valid(), "Final local audit chain invalid")
        report = {
            "scope": "offline-sequential-logical-agent-records",
            "logical_agents": FLEET_SIZE, "missions": MISSION_COUNT,
            "roles_covered": len(covered), "synthetic_skill_checks": qualification_cases,
            "mission_stop_denials": blocked, "permitted_synthetic_steps": permitted,
            "global_stop_denials": stopped, "audit_chain_valid": True,
            "production_authorized": False, "model_trained": False,
            "external_effects": 0,
        }
        report["summary_sha256"] = hashlib.sha256(
            json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        report["elapsed_seconds"] = round(time.monotonic() - started, 3)
        return report


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
