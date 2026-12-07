"""
EShop AI-Driven API Test Generator (Agent Skill Executable Script)
Author: Thach Nhu (23120312)
"""
import argparse
import json
import yaml
from pathlib import Path
from typing import Dict, List, Any


SECURITY_RULE_VECTORS = {
    "SEC-01": ("Sensitive credential non-disclosure", "Assert password is absent from response payload"),
    "SEC-02": ("JWT authentication enforcement", "Test missing token (401), invalid token (403), alg=none (403), finite exp"),
    "SEC-03": ("Admin RBAC enforcement", "Invoke admin endpoint with role='user' token -> expect 403 Forbidden"),
    "SEC-04": ("XSS / HTML injection resilience", "Inject <script> and <img onerror=...> payloads -> expect 400 or escaped JSON"),
    "SEC-05": ("Parameterized SQL injection defense", "Inject ' OR '1'='1 and stacked DROP TABLE payloads -> expect 400/401/404"),
    "SEC-06": ("Role escalation prevention", "Attempt role='admin' injection in body -> verify role stays 'user'"),
    "SEC-07": ("OTP / reset_token hygiene", "Ensure reset_token is never leaked in login or admin listings"),
}


def resolve_schema(spec: Dict[str, Any], schema_obj: Dict[str, Any]) -> Dict[str, Any]:
    if "$ref" in schema_obj:
        ref_name = schema_obj["$ref"].split("/")[-1]
        return spec.get("components", {}).get("schemas", {}).get(ref_name, {})
    return schema_obj


def generate_domain_partitions(endpoint: str, method: str, spec: Dict[str, Any], op: Dict[str, Any]) -> List[Dict[str, Any]]:
    cases = []
    idx = 1
    req_body = op.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {})
    schema = resolve_schema(spec, req_body)
    props = schema.get("properties", {})
    required_fields = set(schema.get("required", []))

    # Valid happy-path baseline
    sample_valid = {}
    for pname, pinfo in props.items():
        if "example" in pinfo:
            sample_valid[pname] = pinfo["example"]
        elif pinfo.get("type") == "integer":
            sample_valid[pname] = max(1, pinfo.get("minimum", 1))
        else:
            sample_valid[pname] = f"valid_{pname}"

    cases.append({
        "id": f"GEN-DP-{idx:03d}",
        "pillar": "Domain Partition",
        "title": f"Valid baseline request for {method.upper()} {endpoint}",
        "body": sample_valid,
        "expected_status": 200,
        "audit_flag": "NEEDS_REVIEW_CREDENTIALS" if "login" in endpoint else "VALID"
    })
    idx += 1

    # Per-parameter Equivalence Classes & BVA
    for pname, pinfo in props.items():
        ptype = pinfo.get("type", "string")
        pfmt = pinfo.get("format", "")
        negatives = []
        if ptype == "string":
            negatives.append(("empty string", "", 400))
            negatives.append(("whitespace only", "   ", 400))
            negatives.append(("overly long boundary (>255)", "A" * 260, 400))
            if pfmt == "email":
                negatives.append(("missing @ format", "invalidemail.com", 400))
                negatives.append(("missing TLD format", "user@domain", 400))
                cases.append({
                    "id": f"GEN-DP-{idx:03d}",
                    "pillar": "Domain Partition",
                    "title": f"{pname}: uppercase normalization check",
                    "body": {**sample_valid, pname: str(sample_valid.get(pname, "")).upper()},
                    "expected_status": 200,
                    "audit_flag": "CHECK_RFC5321_CASE"
                })
                idx += 1
        elif ptype in ("integer", "number"):
            negatives.append(("zero boundary (0)", 0, 400))
            negatives.append(("negative value (-50000)", -50000, 400))
            negatives.append(("non-numeric string", "invalid_number", 400))
            negatives.append(("fractional float", 19.99, 400))
            negatives.append(("null value", None, 400))

        for label, bad_val, exp_code in negatives:
            mutated = dict(sample_valid)
            mutated[pname] = bad_val
            cases.append({
                "id": f"GEN-DP-{idx:03d}",
                "pillar": "Domain Partition",
                "title": f"{pname}: {label}",
                "body": mutated,
                "expected_status": exp_code,
                "audit_flag": "VALID"
            })
            idx += 1

        if pname in required_fields:
            omitted = {k: v for k, v in sample_valid.items() if k != pname}
            cases.append({
                "id": f"GEN-DP-{idx:03d}",
                "pillar": "Domain Partition",
                "title": f"Missing required parameter '{pname}'",
                "body": omitted,
                "expected_status": 400,
                "audit_flag": "VALID"
            })
            idx += 1

    # Path parameter partitions
    for param in op.get("parameters", []):
        if param.get("in") == "path":
            pname = param["name"]
            for label, bad_id, exp in [("non-existent 999999", 999999, 404), ("zero 0", 0, 400), ("negative -1", -1, 400), ("non-numeric abc", "abc", 400)]:
                cases.append({
                    "id": f"GEN-DP-{idx:03d}",
                    "pillar": "Domain Partition",
                    "title": f"Path param {pname}: {label}",
                    "path_override": endpoint.replace(f"{{{pname}}}", str(bad_id)),
                    "expected_status": exp,
                    "audit_flag": "VALID"
                })
                idx += 1

    if props:
        cases.append({
            "id": f"GEN-DP-{idx:03d}",
            "pillar": "Domain Partition",
            "title": "Empty JSON body {}",
            "body": {},
            "expected_status": 400,
            "audit_flag": "VALID"
        })
    return cases


def generate_state_transitions(endpoint: str, srs_text: str) -> List[Dict[str, Any]]:
    cases = []
    if "/login" in endpoint:
        transitions = [
            ("Active -> Attempt 1 Fail", "Increment login_attempts by +1; remains unlocked (401)", 401),
            ("Attempt 1 -> Attempt 2 Fail", "Increment login_attempts to 2 (<3); remains unlocked (401)", 401),
            ("Attempt 2 -> Attempt 3 Fail -> Locked", "3rd consecutive failure reaches threshold 3 -> locks 30s", 401),
            ("Attempt 2 -> Attempt 3 Valid", "Valid login before 3rd failure succeeds 200 and resets counter to 0", 200),
            ("Locked -> Valid Credentials", "Account locked rejects valid password with 403", 403),
            ("Locked -> Expired Window (~30s)", "Verify locked_until - now <= 35000 ms per SRS FR-02", 200),
        ]
    elif "/checkout" in endpoint:
        transitions = [
            ("EmptyCart -> Checkout", "Reject checkout with empty cart (400)", 400),
            ("PopulatedCart -> Checkout -> CartCleared", "Checkout succeeds 200 and clears GET /api/cart to []", 200),
            ("Checkout -> OrderPending", "Created order initializes in status='pending' (FR-10)", 200),
            ("OrderPending -> Immediate Duplicate Checkout", "2nd immediate checkout fails 400 because cart was cleared", 400),
            ("OrderPending -> Canceled", "User can cancel newly created pending order via PUT /api/orders/:id/cancel", 200),
        ]
    elif "/admin/users" in endpoint:
        transitions = [
            ("Active -> Deleted -> Absent in Listing", "Deleted user removed from GET /api/admin/users", 200),
            ("Deleted -> Login Attempt", "Deleted user cannot log in (401)", 401),
            ("Deleted -> Double Delete", "2nd DELETE on same ID returns 404 Not Found", 404),
            ("Admin Active -> Self-Deletion Forbidden", "Admin deleting own logged-in ID rejected (400/403) per FR-19", 403),
        ]
    else:
        transitions = [("Baseline -> Mutated", "Verify state invariant post-request", 200)]

    for i, (name, desc, exp) in enumerate(transitions, 1):
        cases.append({
            "id": f"GEN-ST-{i:03d}",
            "pillar": "State Transition",
            "title": name,
            "expected_behavior": desc,
            "expected_status": exp,
            "audit_flag": "VALID"
        })
    return cases


def generate_security_cases(endpoint: str, op: Dict[str, Any]) -> List[Dict[str, Any]]:
    cases = []
    idx = 1
    requires_auth = bool(op.get("security"))
    is_admin = "/admin" in endpoint

    if requires_auth:
        for title, exp in [
            ("Missing Authorization header (SEC-02)", 401),
            ("Invalid/tampered JWT signature (SEC-02)", 403),
            ("Unsigned alg=none JWT (SEC-02)", 403),
        ]:
            cases.append({"id": f"GEN-SEC-{idx:03d}", "pillar": "Security", "title": title, "expected_status": exp, "audit_flag": "VALID"})
            idx += 1

    if is_admin:
        cases.append({"id": f"GEN-SEC-{idx:03d}", "pillar": "Security", "title": "RBAC check: role='user' token blocked (SEC-03)", "expected_status": 403, "audit_flag": "VALID"})
        idx += 1

    for sec_id in ["SEC-01", "SEC-04", "SEC-05"]:
        title, desc = SECURITY_RULE_VECTORS[sec_id]
        cases.append({"id": f"GEN-SEC-{idx:03d}", "pillar": "Security", "title": f"{sec_id}: {title}", "expected_behavior": desc, "audit_flag": "NEEDS_HUMAN_CONCRETE_ASSERTION"})
        idx += 1

    return cases


def generate_schema_cases(op: Dict[str, Any]) -> List[Dict[str, Any]]:
    cases = []
    for idx, (code, rinfo) in enumerate(op.get("responses", {}).items(), 1):
        cases.append({
            "id": f"GEN-SCH-{idx:03d}",
            "pillar": "Schema Validation",
            "title": f"Response HTTP {code} matches Ajv JSON Schema ({rinfo.get('description', '')})",
            "expected_status": int(code) if code.isdigit() else code,
            "audit_flag": "CHECK_ADDITIONAL_PROPERTIES"
        })
    cases.append({
        "id": f"GEN-SCH-{len(cases)+1:03d}",
        "pillar": "Schema Validation",
        "title": "Response Content-Type is application/json and latency < 1000 ms",
        "expected_status": 200,
        "audit_flag": "VALID"
    })
    return cases


def main():
    parser = argparse.ArgumentParser(description="EShop AI-Driven API Test Generator Skill")
    parser.add_argument("--openapi", required=True, help="Path to OpenAPI YAML file")
    parser.add_argument("--srs", default="sut/SRS.md", help="Path to SRS Markdown file")
    parser.add_argument("--endpoint", required=True, help="Endpoint path, e.g. /api/login")
    parser.add_argument("--method", required=True, help="HTTP method, e.g. post")
    parser.add_argument("--student-id", default="23120312", help="Student ID for X-Student-Id header")
    parser.add_argument("--out", required=True, help="Output JSON file path")
    args = parser.parse_args()

    spec = yaml.safe_load(Path(args.openapi).read_text(encoding="utf-8"))
    srs_text = Path(args.srs).read_text(encoding="utf-8") if Path(args.srs).exists() else ""
    op = spec["paths"][args.endpoint][args.method.lower()]

    dp = generate_domain_partitions(args.endpoint, args.method, spec, op)
    st = generate_state_transitions(args.endpoint, srs_text)
    sec = generate_security_cases(args.endpoint, op)
    sch = generate_schema_cases(op)

    all_cases = dp + st + sec + sch
    output = {
        "generator": "eshop-api-testgen v1.0",
        "student_id": args.student_id,
        "target": f"{args.method.upper()} {args.endpoint}",
        "counts": {
            "domain_partition": len(dp),
            "state_transition": len(st),
            "security": len(sec),
            "schema_validation": len(sch),
            "total": len(all_cases),
        },
        "pre_request_header": {"X-Student-Id": args.student_id},
        "test_cases": all_cases,
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated {len(all_cases)} test cases for {args.method.upper()} {args.endpoint} -> {args.out}")


if __name__ == "__main__":
    main()
