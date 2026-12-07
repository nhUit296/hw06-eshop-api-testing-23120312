# HW06 — API Testing (EShop SUT)

- **Student:** Thach Nhu (`23120312`)
- **Public Repository:** https://github.com/nhUit296/hw06-eshop-api-testing-23120312
- **GitHub Issues:** https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues
- **SUT Baseline:** `https://github.com/ttbhanh/eshop-sut` (commit `85af3ba875c88283615e22cb108f13e2fccaf0e9`)

---

## 1. Test Summary Report

| Metric | Count | Details |
|---|---|---|
| **APIs Tested** | **3** | `FR-02` (`POST /api/login`), `FR-08` (`POST /api/checkout`), `FR-19` (`GET /api/admin/users`, `DELETE /api/admin/users/:id`) |
| **Test Cases Generated (AI)** | **114** | 38 per API (Audited: **90 VALID**, **15 INCOMPLETE**, **9 INVALID** — all invalid/incomplete cases corrected) |
| **Test Cases Added (Human Extended)** | **18** | 6 per API focusing on security (`SEC-01..07`), cross-endpoint flows, and state transitions |
| **Test Cases Executed (Main Suite)** | **132** | 44 per API via Newman against `http://127.0.0.1:3000` with `X-Student-Id: 23120312` |
| **Test Cases Passed** | **67** | `FR-02`: 23 · `FR-08`: 20 · `FR-19`: 24 (plus `7/7` Data-Driven CSV Runner, `21/21` CI Baseline) |
| **Test Cases Failed** | **65** | `FR-02`: 21 · `FR-08`: 24 · `FR-19`: 20 (100% genuine SUT defects, 0 script errors) |
| **Genuine Bugs Reported** | **15** | `BUG-01` – `BUG-15`, all filed on GitHub Issues (`#1`–`#15`) with attached evidence screenshots |

---

## 2. Self-Assessment Table (Section 15)

| No. | Criteria | Grade | Self-Assessed Grade |
|---|---|---|---|
| 1 | API 1 (`FR-02: Login & Lockout`) — full pipeline (generate + audit + extend + execute + bugs) | 30 | **29** |
| 2 | API 2 (`FR-08: Checkout`) — full pipeline (generate + audit + extend + execute + bugs) | 30 | **29** |
| 3 | API 3 (`FR-19: Admin User Management`) — full pipeline (generate + audit + extend + execute + bugs) | 30 | **29** |
| 4 | Agent Skills (AI-driven test generator + diagram + pseudocode + OpenAPI audit) | 10 | **8** |
| **Total** | | **100** | **95** |

---

## 3. Repository Map & Key Deliverables

- **Main Report:** [docs/MAIN_REPORT.md](docs/MAIN_REPORT.md) & [docs/MAIN_REPORT.pdf](docs/MAIN_REPORT.pdf)
- **CI/CD Report:** [docs/CICD_REPORT.md](docs/CICD_REPORT.md) & [docs/CICD_REPORT.pdf](docs/CICD_REPORT.pdf) ([Passing Run #2](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/actions/runs/47745897420) · [1-Fail Run #3](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/actions/runs/47745984708))
- **Bug Report:** [docs/BUG_REPORT.md](docs/BUG_REPORT.md) & [docs/BUG_REPORT.pdf](docs/BUG_REPORT.pdf) ([Issues #1–#15](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues))
- **AI Critique & Audit Report:** [docs/AI_CRITIQUE_AND_AUDIT_REPORT.md](docs/AI_CRITIQUE_AND_AUDIT_REPORT.md) & [docs/AI_CRITIQUE_AND_AUDIT_REPORT.pdf](docs/AI_CRITIQUE_AND_AUDIT_REPORT.pdf)
- **Postman Collection & Environment:** [postman/EShop_HW06_23120312.postman_collection.json](postman/EShop_HW06_23120312.postman_collection.json), [postman/EShop_Local.postman_environment.json](postman/EShop_Local.postman_environment.json), [postman/EShop_DataDriven_Runner_23120312.postman_collection.json](postman/EShop_DataDriven_Runner_23120312.postman_collection.json)
- **Newman HTML Reports:** [reports/newman_report.html](reports/newman_report.html), [reports/newman_datadriven_report.html](reports/newman_datadriven_report.html)
- **Excel Test Workbook:** [excel/23120312_HW06_API_TestCases.xlsx](excel/23120312_HW06_API_TestCases.xlsx)
- **Agent Skill & Diagram:** [agent-skill/eshop-api-testgen/SKILL.md](agent-skill/eshop-api-testgen/SKILL.md), [agent-skill/DESIGN_AND_PSEUDOCODE.md](agent-skill/DESIGN_AND_PSEUDOCODE.md), [agent-skill/ai_test_generator_architecture.drawio](agent-skill/ai_test_generator_architecture.drawio)
- **Audited OpenAPI Spec:** [openapi/eshop-openapi.yaml](openapi/eshop-openapi.yaml) & [openapi/OPENAPI_AUDIT.md](openapi/OPENAPI_AUDIT.md)
- **Git Commit Log:** [git_commit_log.txt](git_commit_log.txt)

---

## 4. Reproducing Local Newman Execution

```bash
cd backend && npm install && cd ..
npm install
node backend/database.js
node backend/server.js   # runs on http://127.0.0.1:3000

# In another terminal:
npx newman run postman/EShop_HW06_23120312.postman_collection.json \
  -e postman/EShop_Local.postman_environment.json \
  -r cli,htmlextra \
  --reporter-htmlextra-export reports/newman_report.html \
  --suppress-exit-code

# Data-Driven Partition Runner (after re-seeding DB):
node backend/database.js
npx newman run postman/EShop_DataDriven_Runner_23120312.postman_collection.json \
  -e postman/EShop_Local.postman_environment.json \
  -d postman/data/fr02_login_partitions.csv
```
