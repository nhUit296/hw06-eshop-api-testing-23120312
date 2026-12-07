---
name: eshop-api-testgen
description: Step-by-step AI-driven API test case generator and human-audit scaffold for EShop OpenAPI/Markdown specifications. Generates Domain Partition, State Transition, Security (SEC-01..SEC-07), and JSON Schema tests, enforces an Audit Gate, and exports Postman collections with X-Student-Id injection.
---

# EShop AI-Driven API Test Generator Skill

## When to Use
Use this skill whenever generating structured, spec-traceable API test suites from an OpenAPI YAML (`openapi/eshop-openapi.yaml`) or Markdown API specification (`sut/api_specification.md`) paired with functional/security requirements (`sut/SRS.md`).

## Workflow (4-Pillar Step-by-Step Pipeline)
1. **Parse & Normalize Spec**: Load target endpoint definitions, parameter types, required fields, security schemes, and SRS business rules (`FR-*`, `SEC-01..07`).
2. **Stage 1 — Domain Partition & BVA**: Generate positive equivalence classes, negative invalid formats, boundary lengths/integers, null/missing keys, and type-confusion payloads.
3. **Stage 2 — State Machine Transitions**: Extract valid and forbidden transitions (`Active -> Failed_1 -> Failed_2 -> Locked_30s`, `EmptyCart -> Populated -> OrderPending -> CartCleared`, `ActiveUser -> DeletedUser -> SelfDeleteForbidden`).
4. **Stage 3 — Security Vectors (`SEC-01..07`)**: Inject unauthenticated (`401`), malformed/forged/alg=none JWT (`403`), RBAC escalation (`SEC-03`), SQLi (`SEC-05`), XSS (`SEC-04`), secret non-disclosure (`SEC-01/SEC-07`), and cross-endpoint IDOR/price tampering checks.
5. **Stage 4 — Schema Contract & Audit Gate**: Build Ajv JSON Schemas (`additionalProperties` check on sensitive fields), flag ambiguous/hallucinated cases for human review (`VALID` / `INVALID` / `INCOMPLETE`), and emit Newman-ready Postman requests with `X-Student-Id` Pre-request injection.

## Execution Command
```bash
python agent-skill/eshop-api-testgen/scripts/generate_api_tests.py \
  --openapi openapi/eshop-openapi.yaml \
  --endpoint /api/login \
  --method post \
  --student-id 23120312 \
  --out agent-skill/sample_output_fr02.json
```
