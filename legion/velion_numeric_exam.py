"""Paired numerical exam through the existing VELION loopback chat service.

Only six frozen public synthetic cases, two per category. Model answers are
untrusted; independent LEGION scoring never authorizes work. A completed HTTP
request is not proof of model quality. No external provider fallback.
"""
import hashlib
import http.client
import json
import os
import re

from legion.data_analyst_cases import build_cases, prompt_for, dataset_sha256
from legion.data_analyst_exam import score_case

SOURCE_REVISION = "beaa1b7c774601a417c718be4ed4b7b22ba1c195"
MODEL = "smollm2:1.7b-instruct-q4_K_M"
PORT = 4174
MODES = ("STANDARD", "MAX")
CASES = tuple(build_cases()[i] for i in (0, 9, 10, 19, 20, 29))
SHA = re.compile(r"[a-f0-9]{64}")


def digest(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


def validate_response(result, messages, mode):
    if type(result) is not dict or set(result) != {"answer", "receipt"}:
        raise ValueError("INVALID_RESPONSE")
    answer, receipt = result["answer"], result["receipt"]
    if type(answer) is not str or not 0 < len(answer) <= 4000 or type(receipt) is not dict:
        raise ValueError("INVALID_RESPONSE")
    required = {
        "provider": "ollama-local", "requestedModel": MODEL, "returnedModel": MODEL,
        "outcome": "MODEL_RESPONSE_RECEIVED", "toolAccess": "NONE",
        "responseMode": mode, "qualityVerified": False, "approval": "NOT_GRANTED",
        "modelCalls": 2 if mode == "MAX" else 1,
        "inputSha256": digest(json.dumps(messages, ensure_ascii=False, separators=(",", ":"))),
        "outputSha256": digest(answer),
    }
    if any(type(receipt.get(k)) is not type(v) or receipt.get(k) != v for k, v in required.items()):
        raise ValueError("RECEIPT_MISMATCH")
    if mode == "MAX" and (
        receipt.get("reviewScope") != "SAME_MODEL_LOCAL_SELF_REVIEW_ONLY"
        or type(receipt.get("draftSha256")) is not str
        or not SHA.fullmatch(receipt["draftSha256"])
    ):
        raise ValueError("REVIEW_RECEIPT_MISSING")
    return answer, receipt


def request_candidate(case, mode, token):
    if case not in CASES or mode not in MODES:
        raise ValueError("UNREVIEWED_CASE_OR_MODE")
    if type(token) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{32,128}", token):
        raise ValueError("LOCAL_TOKEN_REQUIRED")
    messages = [{"role": "user", "content": prompt_for(case)}]
    body = json.dumps({"messages": messages, "responseMode": mode}).encode()
    with_connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=100)
    try:
        with_connection.request("POST", "/api/chat", body=body, headers={
            "Origin": f"http://127.0.0.1:{PORT}", "Authorization": "Bearer " + token,
            "Content-Type": "application/json", "Accept": "application/json",
        })
        response = with_connection.getresponse()
        if response.status != 200 or "application/json" not in response.getheader("Content-Type", ""):
            raise ValueError("VELION_UNAVAILABLE")
        raw = response.read(65537)
        if len(raw) > 65536:
            raise ValueError("RESPONSE_LIMIT")
        return validate_response(json.loads(raw), messages, mode)
    finally:
        with_connection.close()


def run(candidate):
    rows = []
    for index, case in enumerate(CASES):
        # Alternate order to reduce simple warm-up bias.
        for mode in MODES if index % 2 == 0 else reversed(MODES):
            try:
                answer, receipt = candidate(case, mode)
                # Re-validate even if the transport was injected for tests.
                answer, receipt = validate_response({"answer": answer, "receipt": receipt},
                    [{"role": "user", "content": prompt_for(case)}], mode)
                row = score_case(case, answer)
                row.update(mode=mode, response_received=True, reported_model_calls=receipt["modelCalls"])
            except Exception:
                row = {"case_id": case.id, "category": case.category, "mode": mode,
                       "passed": False, "errors": ["CANDIDATE_UNAVAILABLE_OR_INVALID_RECEIPT"],
                       "response_received": False, "reported_model_calls": 0}
            rows.append(row)
    scores = {mode: {"passed": sum(r["passed"] for r in rows if r["mode"] == mode),
                     "received": sum(r["response_received"] for r in rows if r["mode"] == mode),
                     "total": len(CASES)} for mode in MODES}
    return {"source_revision": SOURCE_REVISION, "model": MODEL,
            "dataset_sha256": dataset_sha256(CASES), "scores": scores,
            "reported_model_calls": sum(r["reported_model_calls"] for r in rows),
            "rows": rows, "evidence_sha256": digest(json.dumps(rows, sort_keys=True, separators=(",", ":"))),
            "production_authorized": False, "professional_qualified": False,
            "external_effects": 0, "scope": "public synthetic paired arithmetic rubric"}


def main():
    if os.getenv("LEGION_VELION_NUMERIC_PROBE") != "I_APPROVE_SYNTHETIC_LOCAL_INFERENCE":
        raise SystemExit("EXPLICIT_LOCAL_PROBE_REQUIRED")
    token = os.getenv("VELION_CHAT_TOKEN", "")
    result = run(lambda case, mode: request_candidate(case, mode, token))
    print(json.dumps(result, sort_keys=True, indent=2))
    if any(x["received"] != len(CASES) for x in result["scores"].values()):
        raise SystemExit("INCOMPLETE_MODEL_SESSION")


if __name__ == "__main__":
    main()
