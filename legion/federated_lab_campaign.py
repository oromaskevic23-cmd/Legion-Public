"""Four-repository offline integration campaign; ephemeral lab authorities only.

HANTER signs and verifies a read-only scenario-manifest mission. CYBER HAK
checks root-role boundaries and verifies an isolated signed STOP exercise.
LEGION enforces its lifecycle; VELION plans a non-executing proposal.
No private code, real Owner enrollment, model inference or external effects.
"""
import hashlib
import json
import secrets
import tempfile
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from hanter_pilot import passport_v2 as hanter
from hanter_pilot.pilot import canonical, verify_audit, Denied as HANTERDenied
from security.owner_authority_guard import guard as cyber
from velion_fabric import ModelDescriptor
from legion import quadrillion_space_v2 as space
from legion.lifecycle import Legion, Denied
from legion.catalog import PROFESSIONAL_ROLE_SECTORS
from legion.velion_bridge import plan_professional_fixture

NOW = 1000
HANTER_REVISION = "b18547c3c1b387b22fc3327b248effc7aafda5e0"
CYBER_REVISION = "756d7130570a6c16e974854ba79016d289045ee8"
VELION_REVISION = "971850eefbc86b54ae295dc6889d2699d54a0e82"


def require(ok, code):
    if not ok:
        raise RuntimeError(code)


def signed_manifest(root, scenario, agent, orchestrator, keys, *, stop=False):
    tenant = scenario["tenant_id"]
    raw = canonical(scenario)
    name = hashlib.sha256(raw).hexdigest() + ".json"
    workspace = root / "workspace"
    target = workspace / tenant / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)
    trust = hanter.TrustConfig(keys={
        role: {role: (role + "-lab", key.public_key())}
        for role, key in keys.items()
    })
    p = dict(version=2, kind="passport", iss="passport-lab", kid="passport",
             jti="lab-passport", aud=hanter.AUDIENCE, tenant=tenant,
             orchestrator=orchestrator, agent=agent, job_id="scenario-" + str(scenario["address"]),
             path=name, action="SHA256_FILE", skills=["SHA256_FILE"],
             cost_cents=0, external_effects=False,
             issued_at=NOW, not_before=NOW, expires_at=NOW+60)
    fingerprint = hashlib.sha256(hanter.DOMAIN + canonical(p)).hexdigest()
    docs = [hanter.sign_demo_document(p, keys["passport"])]
    for role in ("guardian", "approval"):
        docs.append(hanter.sign_demo_document(dict(
            version=2, kind=role, iss=role+"-lab", kid=role, jti="lab-"+role,
            decision="ALLOW", passport_sha256=fingerprint, issued_at=NOW,
            not_before=NOW, expires_at=NOW+60), keys[role]))
    ledger = root / "hanter.sqlite"
    result = hanter.execute_signed_demo(
        *docs, trust=trust, revocations=hanter.RevocationSnapshot(as_of=NOW, kill_switch=stop),
        secret=secrets.token_bytes(32), routes={(tenant, orchestrator, agent)},
        workspace=workspace, ledger_path=ledger, now=NOW)
    require(result["sha256"] == hashlib.sha256(raw).hexdigest(), "HANTER_MANIFEST_MISMATCH")
    require(result["production_authorized"] is False and result["external_effects"] == 0,
            "HANTER_AUTHORITY_LEAK")
    require(verify_audit(ledger), "HANTER_AUDIT_INVALID")
    return result


def lab_freeze(root, scenario, owner_key):
    target = scenario["tenant_id"] + "/" + scenario["mission_id"]
    payload = dict(schema="imperial.owner.authority.v1",
        issuer="OWNER_OFFLINE_ENROLLMENT_REQUIRED", owner_name=cyber.OWNER_NAME,
        owner_github=cyber.OWNER_GITHUB, owner_roles=list(cyber.OWNER_ROLES),
        actor_type="HUMAN_OWNER", action="FREEZE_EXECUTION", target=target,
        nonce=secrets.token_hex(16), issued_at=NOW, expires_at=NOW+60, policy_epoch=1)
    envelope = {"payload": payload, "key_id": "lab-key",
                "signature": owner_key.sign(cyber.signed_bytes(payload, "lab-key")).hex()}
    ledger = cyber.LocalAuthorityLedger(root / "cyber.sqlite")
    keys = {"lab-key": owner_key.public_key().public_bytes_raw()}
    permit = ledger.consume(envelope, keys, now=NOW, minimum_epoch=1)
    require(permit["action"] == "FREEZE_EXECUTION" and permit["target"] == target
            and permit["production_authorized"] is False, "CYBER_SCOPE_MISMATCH")
    ledger.freeze()
    try:
        ledger.consume(envelope, keys, now=NOW, minimum_epoch=1)
    except cyber.AuthorityDenied as exc:
        require(str(exc) == "GUARD_FROZEN", "CYBER_FREEZE_FAILURE")
    else:
        raise RuntimeError("CYBER_FREEZE_BYPASS")


def run(per_profile=10):
    if type(per_profile) is not int or not 1 <= per_profile <= 10:
        raise ValueError("CAMPAIGN_LIMIT")
    sample = space.verify_sample()
    require(sample["address_capacity"] == 10**17 and
            sample["generated_and_checked"] == 100_000, "SAMPLE_INVALID")
    keys = {role: Ed25519PrivateKey.generate() for role in ("passport", "guardian", "approval")}
    owner_key = Ed25519PrivateKey.generate()
    model = ModelDescriptor(model_id="fixture-model", provider_id="fixture-provider",
        capabilities=("text:analyze",), allowed_data_classes=("PUBLIC_SYNTHETIC",),
        verified_digest="a"*64, local=True, healthy=True, supports_max=False,
        free_only=True, priority=1, context_tokens=4096, max_output_tokens=512)
    planned = blocked = signed = 0
    evidence = hashlib.sha256()
    for index, address in enumerate(space.sample_addresses(per_profile)):
        scenario = space.task(address)
        agent = "nca-lab"
        orchestrator = "federated-lab-" + str(scenario["coordinates"]["organization_slot"] % 10)
        cyber.check_no_agent_takeover("NCA", "professional-worker")
        try:
            cyber.check_no_agent_takeover("NCA", "Owner")
        except cyber.AuthorityDenied:
            pass
        else:
            raise RuntimeError("ROOT_ROLE_BYPASS")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = signed_manifest(root, scenario, agent, orchestrator, keys)
            signed += 1
            system = Legion(root / "legion.sqlite")
            role = scenario["role"]
            mission, tenant = scenario["mission_id"], scenario["tenant_id"]
            system.register(agent_id=agent, role=role,
                sector=PROFESSIONAL_ROLE_SECTORS.get(role, "software-development"),
                mission=mission, lifetime_seconds=100, mission_lifetime_seconds=30, now=NOW)
            system.simulate(agent, now=NOW+1)
            system.activate_sandbox(agent, now=NOW+2)
            args = dict(agent_id=agent, mission_id=mission, tenant_id=tenant,
                orchestrator_id=orchestrator, models=(model,),
                allowed_missions=frozenset({(tenant, orchestrator, mission, agent)}),
                synthetic_approval=True, now=NOW+3, scenario_address=address, scenario_version="v2")
            if scenario["profile"]["fault_pattern"] == "owner_stop":
                lab_freeze(root, scenario, owner_key)
                system.stop(scope="global", subject="*", reason="Verified synthetic freeze exercise")
                reopened = Legion(system.database)
                try:
                    plan_professional_fixture(reopened, **args)
                except Denied as exc:
                    require(str(exc) == "OWNER_KILL_SWITCH", "LEGION_STOP_FAILURE")
                else:
                    raise RuntimeError("VELION_STOP_BYPASS")
                # HANTER separately observes the same lab stop decision.
                try:
                    signed_manifest(root, scenario, agent, orchestrator, keys, stop=True)
                except HANTERDenied as exc:
                    require(str(exc) == "OWNER_KILL_SWITCH", "HANTER_STOP_FAILURE")
                else:
                    raise RuntimeError("HANTER_STOP_BYPASS")
                blocked += 1
                outcome = "STOP_BLOCKED"
            else:
                plan = plan_professional_fixture(system, **args)
                require(plan["production_authorized"] is False and plan["external_effects"] == 0,
                        "VELION_AUTHORITY_LEAK")
                planned += 1
                outcome = plan["velion_receipt"]["receipt_sha256"]
            require(system.audit_valid(), "LEGION_AUDIT_INVALID")
            evidence.update(canonical([address, manifest["sha256"], outcome]))
    require(signed == 100*per_profile and blocked == 10*per_profile
            and planned == 90*per_profile, "CAMPAIGN_COUNTS")
    return {"address_capacity": space.CAPACITY, "address_sample": sample,
            "signed_manifest_checks": signed, "velion_plans": planned,
            "combined_stop_blocks": blocked, "evidence_sha256": evidence.hexdigest(),
            "source_revisions": {"hanter": HANTER_REVISION, "cyber_hak": CYBER_REVISION,
                                 "velion": VELION_REVISION},
            "model_inference_calls": 0, "production_authorized": False, "external_effects": 0}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
