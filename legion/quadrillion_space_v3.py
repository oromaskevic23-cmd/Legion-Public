"""LEGION v3: 100 quintillion reversible synthetic scenario addresses.

Adds 1000 campaign slots to the v2 space without changing earlier schemas.
Campaign coordinates select an actual offline lifecycle exercise, a mission
layout label and a workload label. Address capacity is not executed work.
"""
import hashlib
import json
from math import gcd
from legion import quadrillion_space_v2 as base

CAPACITY = 1000 * base.CAPACITY
SCHEMA = "legion.synthetic.address.v3"
FAULTS = ("nominal", "global_stop", "squad_stop", "mission_stop",
          "agent_stop", "pre_registered_stop", "missing_lease",
          "mission_expired", "external_effect", "fourth_unreviewed")
STRIDE = 618033988749891


def decode(address):
    if type(address) is not int or not 0 <= address < CAPACITY:
        raise ValueError("ADDRESS_OUT_OF_RANGE")
    campaign, rest = divmod(address, base.CAPACITY)
    return (campaign, *base.decode(rest))


def encode(coordinates):
    if type(coordinates) is not tuple or len(coordinates) != 7:
        raise ValueError("INVALID_COORDINATES")
    campaign = coordinates[0]
    if type(campaign) is not int or not 0 <= campaign < 1000:
        raise ValueError("INVALID_CAMPAIGN")
    return campaign * base.CAPACITY + base.encode(coordinates[1:])


def task(address):
    campaign, *coords = decode(address)
    previous_address = base.encode(tuple(coords))
    record = base.task(previous_address)
    previous_digest = record.pop("fixture_sha256")
    record.update(schema=SCHEMA, address=address,
                  v2_address=previous_address, v2_fixture_sha256=previous_digest,
                  campaign={"index": campaign, "fault": FAULTS[campaign % 10],
                            "mission_layout": campaign // 10 % 10,
                            "workload_variant": campaign // 100})
    raw = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return {**record, "fixture_sha256": hashlib.sha256(raw.encode()).hexdigest()}


def verify_sample(per_campaign=100):
    if type(per_campaign) is not int or not 1 <= per_campaign <= 100:
        raise ValueError("SAMPLE_LIMIT")
    if gcd(STRIDE, base.CAPACITY) != 1:
        raise RuntimeError("INVALID_STRIDE")
    seen, roles, faults = set(), set(), set()
    chain = hashlib.sha256()
    for campaign in range(1000):
        for index in range(per_campaign):
            offset = (base.CAPACITY - 1 + campaign * 7919 + index * STRIDE) % base.CAPACITY
            address = campaign * base.CAPACITY + offset
            if address in seen or encode(decode(address)) != address:
                raise RuntimeError("ADDRESS_COLLISION_OR_ROUNDTRIP")
            row = task(address)
            if (row["execution_authorized"] is not False
                    or row["production_authorized"] is not False
                    or row["external_effects"] != 0):
                raise RuntimeError("UNSAFE_FIXTURE")
            seen.add(address)
            roles.add(row["role"])
            faults.add(row["campaign"]["fault"])
            chain.update(bytes.fromhex(row["fixture_sha256"]))
    return {"address_capacity": CAPACITY, "generated_and_checked": len(seen),
            "campaigns_covered": 1000, "roles_covered": len(roles),
            "fault_labels_covered": len(faults), "sample_sha256": chain.hexdigest(),
            "model_tasks_executed": 0, "external_effects": 0,
            "scope": "address-and-fixture-verification-only"}


if __name__ == "__main__":
    print(json.dumps(verify_sample(), sort_keys=True, indent=2))
