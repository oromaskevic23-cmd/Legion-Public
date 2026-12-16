"""Addressable synthetic workload space for LEGION, not executed model tasks.

Five independent coordinates of radix 1000 give exactly 10**15 addresses.
The role catalog is deterministic for the checked-out revision. Different
addresses need not represent distinct professional skills or difficulty.
No customer data, credentials, external actions or model training.
"""
import hashlib
import json
from math import gcd

from legion.catalog import ALL_ROLE_INDEX, PROFESSIONAL_ROLE_SECTORS

RADIX = 1000
AXES = ("organization_slot", "mission_slot", "professional_slot",
        "fixture_slot", "condition_slot")
CAPACITY = RADIX ** len(AXES)
SCHEMA = "legion.synthetic.address.v1"
SAMPLE_LIMIT = 100_000
STRIDE = 104729


def decode(address):
    if type(address) is not int or not 0 <= address < CAPACITY:
        raise ValueError("ADDRESS_OUT_OF_RANGE")
    coordinates = [0] * len(AXES)
    for i in range(len(AXES) - 1, -1, -1):
        address, coordinates[i] = divmod(address, RADIX)
    return tuple(coordinates)


def encode(coordinates):
    if type(coordinates) is not tuple or len(coordinates) != len(AXES):
        raise ValueError("INVALID_COORDINATES")
    address = 0
    for coordinate in coordinates:
        if type(coordinate) is not int or not 0 <= coordinate < RADIX:
            raise ValueError("INVALID_COORDINATE")
        address = address * RADIX + coordinate
    return address


def task(address):
    coords = decode(address)
    org, mission, profession, fixture, condition = coords
    roles = tuple(sorted(ALL_ROLE_INDEX))
    if not roles:
        raise RuntimeError("EMPTY_ROLE_CATALOG")
    role = roles[profession % len(roles)]
    # Three decimal condition coordinates are scenario labels, not approvals.
    stop, lease, review = condition // 100, (condition // 10) % 10, condition % 10
    record = {
        "schema": SCHEMA, "address": address,
        "coordinates": dict(zip(AXES, coords)),
        "tenant_id": f"synthetic-org-{org:03d}",
        "mission_id": f"synthetic-mission-{mission:03d}",
        "role": role,
        "sector": PROFESSIONAL_ROLE_SECTORS.get(role, "synthetic-core"),
        "professional_variant": profession // len(roles),
        "fixture": {"record_count": fixture + 1, "synthetic_only": True},
        "condition": {"stop_variant": stop, "lease_variant": lease,
                      "review_variant": review},
        "execution_authorized": False,
        "production_authorized": False,
        "external_effects": 0,
    }
    raw = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return {**record, "fixture_sha256": hashlib.sha256(raw.encode()).hexdigest()}


def sample_addresses(count, *, start=0):
    """Deterministic bounded sample without replacement; not statistical QA."""
    decode(start)
    if type(count) is not int or not 1 <= count <= SAMPLE_LIMIT:
        raise ValueError("SAMPLE_LIMIT")
    if gcd(STRIDE, CAPACITY) != 1:
        raise RuntimeError("INVALID_STRIDE")
    for index in range(count):
        yield (start + index * STRIDE) % CAPACITY


def verify_sample(count=SAMPLE_LIMIT):
    seen = set()
    roles = set()
    chain = hashlib.sha256()
    for address in sample_addresses(count, start=CAPACITY - 1):
        if address in seen or encode(decode(address)) != address:
            raise RuntimeError("ADDRESS_COLLISION_OR_ROUNDTRIP")
        seen.add(address)
        record = task(address)
        if record["production_authorized"] is not False or record["external_effects"] != 0:
            raise RuntimeError("UNSAFE_FIXTURE")
        roles.add(record["role"])
        chain.update(bytes.fromhex(record["fixture_sha256"]))
    return {
        "address_capacity": CAPACITY, "generated_and_checked": len(seen),
        "roles_covered": len(roles), "sample_sha256": chain.hexdigest(),
        "model_tasks_executed": 0, "external_effects": 0,
        "scope": "address-and-fixture-verification-only",
    }


if __name__ == "__main__":
    print(json.dumps(verify_sample(), sort_keys=True, indent=2))
