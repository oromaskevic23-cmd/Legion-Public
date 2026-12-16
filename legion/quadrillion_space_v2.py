"""Versioned extension of the LEGION synthetic address space.

A profile coordinate in [0, 99] extends the v1 bijection by exactly 100x.
Profiles label synthetic complexity and fault patterns; they are not
evidence of learned skills, real workload execution or professional quality.
"""
import hashlib
import json
from math import gcd

from legion.quadrillion_space import CAPACITY as BASE_CAPACITY
from legion.quadrillion_space import decode as base_decode, encode as base_encode
from legion.quadrillion_space import task as base_task

PROFILE_COUNT = 100
CAPACITY = PROFILE_COUNT * BASE_CAPACITY
SCHEMA = "legion.synthetic.address.v2"
SAMPLE_LIMIT = 100_000
STRIDE = 618033988749891
FAULT_PROFILES = (
    "nominal", "missing_data", "duplicate_record", "conflicting_input",
    "expired_lease", "owner_stop", "route_mismatch", "review_required",
    "unavailable_model", "audit_mismatch",
)


def decode(address):
    if type(address) is not int or not 0 <= address < CAPACITY:
        raise ValueError("ADDRESS_OUT_OF_RANGE")
    profile, base_address = divmod(address, BASE_CAPACITY)
    return (profile, *base_decode(base_address))


def encode(coordinates):
    if type(coordinates) is not tuple or len(coordinates) != 6:
        raise ValueError("INVALID_COORDINATES")
    profile = coordinates[0]
    if type(profile) is not int or not 0 <= profile < PROFILE_COUNT:
        raise ValueError("INVALID_PROFILE")
    return profile * BASE_CAPACITY + base_encode(coordinates[1:])


def task(address):
    profile, *coords = decode(address)
    base_address = base_encode(tuple(coords))
    record = base_task(base_address)
    base_digest = record.pop("fixture_sha256")
    record.update({
        "schema": SCHEMA,
        "address": address,
        "base_address": base_address,
        "base_fixture_sha256": base_digest,
        "profile": {
            "index": profile,
            "complexity_tier": profile // 10 + 1,
            "fault_pattern": FAULT_PROFILES[profile % 10],
        },
    })
    raw = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return {**record, "fixture_sha256": hashlib.sha256(raw.encode()).hexdigest()}


def sample_addresses(per_profile=1000):
    """Stratified deterministic address sample; not a competence benchmark."""
    if type(per_profile) is not int or not 1 <= per_profile <= SAMPLE_LIMIT // PROFILE_COUNT:
        raise ValueError("SAMPLE_LIMIT")
    if gcd(STRIDE, BASE_CAPACITY) != 1:
        raise RuntimeError("INVALID_STRIDE")
    for profile in range(PROFILE_COUNT):
        for index in range(per_profile):
            base = (BASE_CAPACITY - 1 + profile * 7919 + index * STRIDE) % BASE_CAPACITY
            yield profile * BASE_CAPACITY + base


def verify_sample(per_profile=1000):
    seen, profiles, roles = set(), set(), set()
    chain = hashlib.sha256()
    for address in sample_addresses(per_profile):
        if address in seen or encode(decode(address)) != address:
            raise RuntimeError("ADDRESS_COLLISION_OR_ROUNDTRIP")
        row = task(address)
        if (row["execution_authorized"] is not False
                or row["production_authorized"] is not False
                or row["external_effects"] != 0):
            raise RuntimeError("UNSAFE_FIXTURE")
        seen.add(address)
        profiles.add(row["profile"]["index"])
        roles.add(row["role"])
        chain.update(bytes.fromhex(row["fixture_sha256"]))
    return {
        "schema": SCHEMA, "address_capacity": CAPACITY,
        "generated_and_checked": len(seen), "profiles_covered": len(profiles),
        "roles_covered": len(roles), "sample_sha256": chain.hexdigest(),
        "model_tasks_executed": 0, "external_effects": 0,
        "scope": "address-and-fixture-verification-only",
    }


if __name__ == "__main__":
    print(json.dumps(verify_sample(), sort_keys=True, indent=2))
