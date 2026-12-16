"""Offline LEGION -> VELION v2 proposal-planning bridge.

The external VELION package must be loaded from the pinned public revision
by the operator/CI. All identities, route approvals and model descriptors
are synthetic. No inference, model download, network call or real authority.
"""
import hashlib
import json

from legion.lifecycle import Denied, Legion
from velion_fabric import Task, ContractError, plan_proposal

VELION_REVISION = "971850eefbc86b54ae295dc6889d2699d54a0e82"
SYNTHETIC_FIXTURE = "Synthetic professional report: review structure and identify missing fields."
CAPABILITY = "text:analyze"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def plan_professional_fixture(system: Legion, *, agent_id, mission_id, tenant_id,
                              orchestrator_id, allowed_missions, models,
                              synthetic_approval=False, now=None, scenario_address=None, scenario_version="v1"):
    """Plan one immutable public fixture, subject to both local gates."""
    ts = system._now(now)
    if type(synthetic_approval) is not bool or not synthetic_approval:
        raise Denied("SYNTHETIC_APPROVAL_REQUIRED")
    if not isinstance(allowed_missions, frozenset):
        raise Denied("MISSION_ROUTE_DENIED")
    with system._db() as cx:
        cx.execute("BEGIN IMMEDIATE")
        row = system._agent(cx, agent_id)
        system._gate(cx, row, ts)
        if row["state"] != "SANDBOX_ACTIVE" or row["simulated_cases"] != 12:
            raise Denied("SIMULATION_FIRST")
        if row["mission"] != mission_id or (
            tenant_id, orchestrator_id, mission_id, agent_id
        ) not in allowed_missions:
            raise Denied("MISSION_ROUTE_DENIED")
        binding = {"agent": agent_id, "mission": mission_id, "role": row["role"],
                   "sector": row["sector"], "fixture": SYNTHETIC_FIXTURE}
        if type(scenario_version) is not str or scenario_version not in ("v1", "v2", "v3"):
            raise Denied("SCENARIO_VERSION_DENIED")
        if scenario_address is not None:
            if scenario_version == "v3":
                from legion.quadrillion_space_v3 import task as synthetic_task
            elif scenario_version == "v2":
                from legion.quadrillion_space_v2 import task as synthetic_task
            else:
                from legion.quadrillion_space import task as synthetic_task
            try:
                scenario = synthetic_task(scenario_address)
            except ValueError:
                raise Denied("SCENARIO_ADDRESS_DENIED") from None
            if (scenario["tenant_id"], scenario["mission_id"], scenario["role"]) != (
                tenant_id, mission_id, row["role"]
            ):
                raise Denied("SCENARIO_BINDING_DENIED")
            # Scenario labels never override real local lifecycle gates.
            binding["scenario_address"] = scenario_address
            binding["scenario_sha256"] = scenario["fixture_sha256"]
        try:
            task = Task(task_id="legion-" + digest(binding)[:32],
                        tenant_id=tenant_id, orchestrator_id=orchestrator_id,
                        agent_id=agent_id, capability=CAPABILITY,
                        data_class="PUBLIC_SYNTHETIC", input_sha256=digest(binding),
                        mode="STANDARD")
            receipt = plan_proposal(
                task, models,
                allowed_routes=frozenset({(tenant_id, orchestrator_id, agent_id)}),
                kill_switch=False, synthetic_approval=True, allow_remote=False)
        except ContractError:
            raise Denied("VELION_PLAN_DENIED") from None
        # Independent contract checks before publishing even a non-executing plan.
        keys = ("task_id", "tenant_id", "orchestrator_id", "agent_id", "capability",
                "data_class", "input_sha256", "mode")
        if (type(receipt) is not dict
                or any(receipt.get(k) != getattr(task, k) for k in keys)
                or receipt.get("schema") != "velion.route.v2"
                or receipt.get("stage") != "ROUTE_PLAN_ONLY"
                or type(receipt.get("planned_cost_cents")) is not int
                or receipt["planned_cost_cents"] != 0
                or receipt.get("execution_authorized") is not False
                or receipt.get("production_authorized") is not False
                or receipt.get("independent_qa_performed") is not False):
            raise Denied("VELION_RECEIPT_DENIED")
        core = {k: v for k, v in receipt.items() if k not in (
            "receipt_sha256", "provenance", "production_authorized", "independent_qa_performed")}
        if receipt.get("receipt_sha256") != digest(core):
            raise Denied("VELION_RECEIPT_DENIED")
        record = {"type": "VELION_SYNTHETIC_ROUTE_PLAN", "agent": agent_id,
                  "mission": mission_id, "receipt_sha256": receipt["receipt_sha256"],
                  "velion_source_revision": VELION_REVISION}
        system._append(cx, record)
        return {"velion_receipt": receipt, "mission": mission_id,
                "source_revision": VELION_REVISION, "synthetic_only": True,
                "inference_performed": False, "production_authorized": False,
                "external_effects": 0}
