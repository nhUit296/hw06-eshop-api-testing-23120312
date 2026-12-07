# HW06 — API Testing Report (EShop SUT)

- **Student Name:** Thach Nhu
- **Student ID:** `23120312`
- **Public GitHub Repository:** https://github.com/nhUit296/hw06-eshop-api-testing-23120312
- **GitHub Issues (Bug Tracker):** https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues
- **SUT Upstream Reference:** https://github.com/ttbhanh/eshop-sut (commit `85af3ba875c88283615e22cb108f13e2fccaf0e9`)
- **Execution Host:** `http://127.0.0.1:3000` (with `X-Student-Id: 23120312` header injected via Pre-request Script)

---

## 1. Selected APIs & Test Summary

| Pool | Feature | Endpoints | AI Gen | VALID | INCOMP | INVAL | Ext | Exec | Pass | Fail | Bugs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Pool A** | **FR-02:** Login & Lockout | `POST /api/login` | 38 | 28 | 6 | 4 | 6 | 44 | 23 | 21 | BUG-01..05 |
| **Pool B** | **FR-08:** Checkout | `POST /api/checkout` | 38 | 30 | 5 | 3 | 6 | 44 | 20 | 24 | BUG-06..10, 15 |
| **Pool C** | **FR-19:** Admin Users | `GET/DELETE /api/admin/users` | 38 | 32 | 4 | 2 | 6 | 44 | 24 | 20 | BUG-11..15 |
| **TOTAL** | **3 APIs** | **4 Endpoints** | **114** | **90** | **15** | **9** | **18** | **132** | **67** | **65** | **15 Bugs** |

- **Data-Driven CSV Runner (`postman/EShop_DataDriven_Runner_23120312.postman_collection.json`):** `7 / 7` iterations passed (`100%`).
- **CI/CD Passing Regression Gate (`postman/EShop_CI_Baseline_Passing.postman_collection.json`):** `21 / 21` passed (`100%`).
- **CI/CD Single-Failure Demo (`TC-FR02-017` enabled):** `21 / 22` passed, `1` failed (`AssertionError: expected 401 but got 403`).

---

## 2. Step-by-Step Methodology Per API

### 2.1 Pool A — FR-02: Login and Account Lockout (`POST /api/login`)
1. **AI Generation (38 cases):** Covered email/password domain partitions (valid, case mismatch, missing `@`/TLD, whitespace, empty/missing fields, >255 chars), account state transitions (`Active -> Failed 1 -> Failed 2 -> Locked 30s -> Reset`), security (`SEC-01` plaintext, `SEC-02` JWT claims/`exp`, `SEC-04` XSS, `SEC-05` SQLi, `SEC-07` `reset_token`, anti-enumeration, role injection), and Ajv JSON Schemas.
2. **Human Audit (28 VALID / 6 INCOMPLETE / 4 INVALID):**
   - Fixed `TC-FR02-008` (`INVALID`: AI assumed whitespace trimming returns 200), `TC-FR02-021` (`INVALID`: AI hardcoded generic 60s blocking sleep instead of checking `locked_until` delta <= 35s against SRS 30s), `TC-FR02-022` (`INVALID`: AI used `password` instead of `newPassword` in `/api/reset-password`), and `TC-FR02-036` (`INVALID`: AI set `additionalProperties: true` which hid plaintext `password` leaks).
   - Tightened 6 `INCOMPLETE` assertions (e.g., added explicit `login_attempts === 1` check in `TC-FR02-015`, strict `password` property ban in `TC-FR02-026`, numeric `exp > iat` in `TC-FR02-030`).
3. **Human Extension (+6 cases, `TC-FR02-039..044`):** Added non-JSON `text/plain` 500 crash check, JSON type confusion (`["admin@eshop.com"]`), cross-endpoint counter delta (`+1` vs `+2`), lockout error privacy check, async `login_attempts = 0` reset check, and `alg=none` JWT rejection.
4. **Execution Outcome:** 23 Passed / 21 Failed, exposing `BUG-01`..`BUG-05`.

### 2.2 Pool B — FR-08: Checkout (`POST /api/checkout`)
1. **AI Generation (38 cases):** Covered `total_amount` & `shipping_address` domain partitions (positive, `0`, negative, non-numeric, `null`, missing, Unicode UTF-8, 600-char boundary, float), checkout state transitions (empty cart, post-checkout cart clear, `pending` initial status, duplicate checkout, `my-orders`, `pending -> canceled`, cart isolation), security (JWT missing/invalid, price tampering to `1` / `-999999`, `user_id`/`status` spoofing, SQLi, XSS, IDOR on `GET /api/orders/:id`), and Ajv schemas.
2. **Human Audit (30 VALID / 5 INCOMPLETE / 3 INVALID):**
   - Fixed `TC-FR08-021` (`INVALID`: hardcoded 200k instead of `6,000,000 * 2`), `TC-FR08-032` (`INVALID`: AI ran positive owner read instead of unauthenticated IDOR probe), and `TC-FR08-037` (`INVALID`: assumed `201 Created` instead of EShop `200 OK` convention).
   - Strengthened 5 `INCOMPLETE` assertions to verify actual persisted order fields (`total_amount`, `shipping_address`) via `GET /api/orders/:id` and chain `GET /api/cart` between double-checkout calls.
3. **Human Extension (+6 cases, `TC-FR08-039..044`):** Added cart-item price tampering (`POST /api/cart` `price=1` -> `POST /api/checkout`), `text/plain` 500 crash check, orphaned JWT of deleted user placing orders, dual post-checkout atomic invariant (`cart: N->0` AND `my-orders: M->M+1`), SQLite string-in-INTEGER attack, and unvalidated expired coupon bypass.
4. **Execution Outcome:** 20 Passed / 24 Failed, exposing `BUG-06`..`BUG-10` and `BUG-15`.

### 2.3 Pool C — FR-19: User Management (Admin) (`GET /api/admin/users`, `DELETE /api/admin/users/:id`)
1. **AI Generation (38 cases):** Covered ID path partitions (valid, `999999`, `0`, `-1`, `'abc'`, `1.5`, trailing slash), listing visibility, Unicode names, lifecycle transitions (`Active -> Deleted -> Absent -> Login 401 -> Double Delete -> Re-register`, Admin self-deletion forbidden), security (`SEC-01`, `SEC-02`, `SEC-03` RBAC, `SEC-05` SQLi, `SEC-07`, forged/alg=none JWTs), and Ajv schemas.
2. **Human Audit (32 VALID / 4 INCOMPLETE / 2 INVALID):**
   - Fixed `TC-FR19-018` (`INVALID`: AI hallucinated non-existent `PUT /api/admin/users/:id/unlock`) and `TC-FR19-036` (`INVALID`: used `{message}` instead of `{error}` in error schema).
   - Corrected 4 `INCOMPLETE` cases (`TC-FR19-009` & `033` added Admin UI-required `phone` column verified against `frontend-admin/src/App.jsx`; `TC-FR19-015` enforced `404` on 2nd delete; `TC-FR19-020` verified downstream order handling).
3. **Human Extension (+6 cases, `TC-FR19-039..044`):** Added deleted-user orphaned JWT check, chained privilege escalation (`PUT /api/users/me` `role=admin` -> login -> `/api/admin/users`), non-admin deleting primary Admin `id=1`, Admin UI `phone` parity, referential integrity (`user_name: null` in `/api/admin/orders`), and `POST /api/admin/users` verb tampering.
4. **Execution Outcome:** 24 Passed / 20 Failed, exposing `BUG-11`..`BUG-15`.

---

## 3. Postman Features Exercised & Execution Evidence

The following Postman + Newman features were implemented in [`postman/EShop_HW06_23120312.postman_collection.json`](../postman/EShop_HW06_23120312.postman_collection.json):
1. **Collections & Feature Folders:** Structured into `FR-02 (44)`, `FR-08 (44)`, and `FR-19 (44)`.
2. **Environments (`EShop_Local.postman_environment.json`):** Stores `baseUrl` (`http://127.0.0.1:3000`), `studentId` (`23120312`), credentials, and runtime tokens/IDs.
3. **Collection Variables:** `studentId` and `suiteVersion`.
4. **Collection-Level Pre-request Script:** Automatically injects `X-Student-Id: 23120312` on every request and logs it to console.
5. **Request Chaining (`pm.sendRequest`):** Isolated fresh-user registration, cart population, checkout verification, and admin state inspection without poisoning seeded accounts.
6. **Test Scripts & Assertions (`pm.test`, `pm.expect`):** Status codes, response headers, latency SLA, business state invariants.
7. **Ajv JSON Schema Validation (`pm.response.to.have.jsonSchema`):** Enforces exact response shapes across 200/401/403/404.
8. **Saved Mock Response Examples:** Stored sample 200 OK responses on key endpoints (`POST /api/login`, `POST /api/checkout`, `GET /api/admin/users`).
9. **Data-Driven Collection Runner (`newman -d`):** Executes `postman/data/fr02_login_partitions.csv` across 7 iterations (`7/7` passed).
10. **Newman CLI + `newman-reporter-htmlextra`:** Generates `reports/newman_report.html` and `reports/newman_datadriven_report.html`.

### Pre-request Script Console Evidence (`X-Student-Id: 23120312` & `127.0.0.1:3000`)
![Pre-request Console Screenshot](../screenshots/newman_prerequest_x_student_id.png)

### Newman HTML Report Summary
![Newman HTML Report](../screenshots/newman_html_report.png)

---

## 4. CI/CD Pipeline & Bug Reports Summary
- **CI/CD Details:** See [`docs/CICD_REPORT.md`](CICD_REPORT.md). Passing Run `#2` (`c9fa4df`, 21/21 pass) and Single-Failing Run `#3` (`80e2502`, 21 pass / 1 fail on `TC-FR02-017`) are verified in GitHub Actions.
- **Bug Reports:** See [`docs/BUG_REPORT.md`](BUG_REPORT.md). All **15 genuine bugs** (`BUG-01`–`BUG-15`) are logged on [GitHub Issues](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues) with Newman execution evidence screenshots attached.
- **OpenAPI Conversion & Audit:** Audited OpenAPI 3.0.3 YAML at [`openapi/eshop-openapi.yaml`](../openapi/eshop-openapi.yaml) and [`openapi/OPENAPI_AUDIT.md`](../openapi/OPENAPI_AUDIT.md).

---

## 5. Agent Skill (AI-Driven API Test Generator)
- **Design & Pseudocode:** See [`agent-skill/DESIGN_AND_PSEUDOCODE.md`](../agent-skill/DESIGN_AND_PSEUDOCODE.md).
- **Reusable Skill & Script:** [`agent-skill/eshop-api-testgen/SKILL.md`](../agent-skill/eshop-api-testgen/SKILL.md) and [`agent-skill/eshop-api-testgen/scripts/generate_api_tests.py`](../agent-skill/eshop-api-testgen/scripts/generate_api_tests.py) (verified generating 27 baseline skeleton cases on `POST /api/login` -> `agent-skill/sample_output_fr02.json`).
- **Architecture Diagram (`.drawio` + `.mmd` + `.png`):**

![AI Test Generator Architecture](../agent-skill/ai_test_generator_architecture.png)

---

## Appendix A: AI Critique (223 words)

While collaborating with Gemini (Antigravity Assistant) on API test generation for EShop, the AI proved effective at rapidly scaffolding standard equivalence classes and boilerplate JSON Schemas, yet exhibited clear blind spots across domain specificity, state invariants, and cross-endpoint security. First, without explicit anchoring to the EShop SRS, the AI relied on generic REST priors—predicting `201 Created` on checkout, assuming a 60-second lockout window rather than EShop's 30-second demo specification, hallucinating a non-existent `/api/admin/users/:id/unlock` endpoint, and configuring Ajv schemas with `additionalProperties: true`, which silently masked plaintext `password` and `reset_token` leakage in `POST /api/login`. Second, the AI consistently tested endpoints in isolation, failing to correlate internal database counters (`login_attempts` incrementing by +2 instead of +1), failing to verify cross-endpoint price integrity between `POST /api/cart` and `POST /api/checkout`, overlooking missing fields expected by the React Admin UI (`phone` in `GET /api/admin/users`), and missing stateless JWT flaws where deleted users retained valid checkout sessions. Third, the AI struggled with implementation-level quirks such as Express body-parser crashing with HTML 500 stack traces on `text/plain` payloads and SQLite manifest typing persisting string values inside integer columns. The core principle I learned is that AI must be driven step-by-step through each testing technique and bounded by a mandatory human audit gate: treat AI outputs as unverified drafts requiring spec cross-checking, state-invariant chaining, and real execution validation against the live system.

---

## Appendix B: AI Audit Report

**Declaration:** *"I use AI tools for the following tasks,"*

| # | AI Tool | Date & Time (+07:00) | Step / Task | Your Prompt | Summary of AI Output & Human Audit Outcome |
|---|---|---|---|---|---|
| 1 | Gemini (Antigravity IDE Assistant) | `2026-12-07 10:35:00 +07:00` | Spec Analysis & OpenAPI Conversion | *"Read `sut/api_specification.md` and `sut/SRS.md`. Convert the EShop endpoints into an OpenAPI 3.0.3 YAML draft (`openapi/eshop-openapi.yaml`), including request/response schemas and `SEC-01..07` notes for FR-02, FR-08, and FR-19."* | Produced OpenAPI 3.0.3 YAML draft. Human Audit (`openapi/OPENAPI_AUDIT.md`) fixed 6 issues: strict `PublicUser`, `200` on `/api/checkout`, `BearerAuth` on `/api/orders/{id}`, `phone` in `AdminUserSummary`, `400/403/404` on `/api/admin/users/{id}`, and `/api/coupon-usage`. |
| 2 | Gemini (Antigravity IDE Assistant) | `2026-12-07 10:39:00 +07:00` | FR-02 Step 1: Domain Partitions & BVA | *"Given `api_specification.md` §1.2 and SRS FR-02 for `POST /api/login`, derive Equivalence Classes and Boundary Values for `email` and `password` and generate 14 test cases."* | Generated `TC-FR02-001..014`. Human Audit: 10 `VALID`, 3 `INCOMPLETE`, 1 `INVALID` (fixed whitespace trimming assumption). |
| 3 | Gemini (Antigravity IDE Assistant) | `2026-12-07 10:40:00 +07:00` | FR-02 Step 2: State Transitions | *"Model the FR-02 account state machine (`Active -> Failed_1 -> Failed_2 -> Locked_30s -> Unlocked/Reset`) and generate 8 state-transition test cases."* | Generated `TC-FR02-015..022`. Human Audit: 5 `VALID`, 1 `INCOMPLETE`, 2 `INVALID` (60s -> 30s `locked_until` delta; `password` -> `newPassword`). |
| 4 | Gemini (Antigravity IDE Assistant) | `2026-12-07 10:40:30 +07:00` | FR-02 Step 3 & 4: Security & Schema | *"Apply `SEC-01..07` to `POST /api/login` for 10 security test cases and 6 Ajv JSON Schema cases."* | Generated `TC-FR02-023..038`. Human Audit: 13 `VALID`, 2 `INCOMPLETE`, 1 `INVALID` (`additionalProperties: true`). Added 6 extended cases (`039..044`). |
| 5 | Gemini (Antigravity IDE Assistant) | `2026-12-07 10:46:30 +07:00` | FR-08 Step 1 & 2: Domain Partitions & State | *"Given `api_specification.md` §4.3 and SRS FR-08 for `POST /api/checkout`, generate 14 Domain Partition/BVA cases and 8 state-transition cases."* | Generated `TC-FR08-001..022`. Human Audit: 18 `VALID`, 3 `INCOMPLETE`, 1 `INVALID` (hardcoded 200k). |
| 6 | Gemini (Antigravity IDE Assistant) | `2026-12-07 10:47:30 +07:00` | FR-08 Step 3 & 4: Security & Schema | *"Apply `SEC-02, SEC-04, SEC-05` and FR-08 rules to `POST /api/checkout` for 10 security cases and 6 Ajv schema cases."* | Generated `TC-FR08-023..038`. Human Audit: 12 `VALID`, 2 `INCOMPLETE`, 2 `INVALID` (IDOR & `201 -> 200`). Added 6 extended cases (`039..044`). |
| 7 | Gemini (Antigravity IDE Assistant) | `2026-12-07 10:52:30 +07:00` | FR-19 Step 1 & 2: Domain Partitions & State | *"Given `api_specification.md` §6.1 and SRS FR-19 for `GET/DELETE /api/admin/users`, generate 12 Domain Partition cases and 8 state-transition cases."* | Generated `TC-FR19-001..020`. Human Audit: 16 `VALID`, 3 `INCOMPLETE` (missing `phone`), 1 `INVALID` (hallucinated `/unlock`). |
| 8 | Gemini (Antigravity IDE Assistant) | `2026-12-07 10:53:30 +07:00` | FR-19 Step 3 & 4: Security & Schema | *"Apply `SEC-01..07` and FR-12/FR-19 RBAC rules for 12 security cases and 6 Ajv schema cases."* | Generated `TC-FR19-021..038`. Human Audit: 16 `VALID`, 1 `INCOMPLETE`, 1 `INVALID` (`{message}` -> `{error}`). Added 6 extended cases (`039..044`). |
| 9 | Gemini (Antigravity IDE Assistant) | `2026-12-07 10:50:00 +07:00` | Postman & Newman Automation | *"Compile all 132 cases into Postman v2.1 with Pre-request `X-Student-Id: 23120312`, Ajv schemas, mock examples, and CSV runner; run via Newman on `127.0.0.1:3000`."* | Built runnable suite, fixed nested `pm.sendRequest` async assertions, verified 132 executed (67 PASS, 65 FAIL) and 7/7 CSV PASS. |
| 10 | Gemini (Antigravity IDE Assistant) | `2026-12-07 11:00:30 +07:00` | Agent Skill Implementation | *"Implement the human-designed 4-pillar generator as a reusable Agent Skill (`agent-skill/eshop-api-testgen/`) and verify on `/api/login`."* | Implemented executable Python generator producing 27 baseline skeleton cases for `/api/login`. |

*(Standalone copy also archived in [`docs/AI_CRITIQUE_AND_AUDIT_REPORT.md`](AI_CRITIQUE_AND_AUDIT_REPORT.md) and `.pdf`.)*
