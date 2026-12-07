# CI/CD Pipeline Report — EShop API Testing (HW06)

- **Student:** Thach Nhu (`23120312`)
- **Repository:** https://github.com/nhUit296/hw06-eshop-api-testing-23120312
- **Workflow File:** [`.github/workflows/api-tests.yml`](../.github/workflows/api-tests.yml)

---

## 1. Pipeline Configuration
The GitHub Actions workflow runs automatically on every `push` / `pull_request` to `main` (and manual `workflow_dispatch`) on `ubuntu-latest`:
1. **Checkout & Runtime:** Checks out the repository (`actions/checkout@v4`) and sets up Node.js 22 (`actions/setup-node@v4`).
2. **Dependency Installation:** Installs Newman and `newman-reporter-htmlextra` (`npm ci` in root) and EShop backend dependencies (`npm install` inside `backend/`).
3. **SUT Bootstrapping:** Seeds a deterministic SQLite database (`node backend/database.js`), starts the Express server in background on `http://127.0.0.1:3000`, and polls `/api/products` until healthy.
4. **Newman Execution:** Executes the CI regression collection (`postman/EShop_CI_Baseline_Passing.postman_collection.json`) with `X-Student-Id: 23120312` injected via Pre-request Script, plus archives the full 132-case HTML report artifact (`actions/upload-artifact@v4`).

---

## 2. Sample Pipeline Runs

| Run Type | Commit SHA | Commit Message | Assertions Executed | Passed | Failed | Status | GitHub Actions Run Link |
|---|---|---|---|---|---|---|---|
| **All Passing Run** | `c9fa4dfb80aea63fc9051a752e09e7faf01b7a7b` | `ci: use npm install for backend lockfile compatibility (all passing run)` | 21 | 21 | **0** | **Success** | https://github.com/nhUit296/hw06-eshop-api-testing-23120312/actions/runs/47745897420 |
| **One Test Case Failing Run** | `80e2502fb541aa66216b9bc981f93adcfc795cef` | `test(ci): enable FR-02 lockout threshold assertion (1 failing case demo)` | 22 | 21 | **1** | **Failure** | https://github.com/nhUit296/hw06-eshop-api-testing-23120312/actions/runs/47745984708 |

### 2.1 Sample Run 1 — All API Test Cases Passing (`#2`)
- **Run Link:** https://github.com/nhUit296/hw06-eshop-api-testing-23120312/actions/runs/47745897420
- **Summary:** All 21 verified regression test cases across `FR-02`, `FR-08`, and `FR-19` passed in 24s total job time, producing artifact `newman-ci-report-2`.

![CI All Passing Run](../screenshots/ci_run_passing.png)

### 2.2 Sample Run 2 — One Test Case Failing (`#3`)
- **Run Link:** https://github.com/nhUit296/hw06-eshop-api-testing-23120312/actions/runs/47745984708
- **Failing Test Case:** `[TC-FR02-017] 3rd consecutive failed login returns 401 before lock activates on 4th attempt`
- **Failure Output Observed in CI Log:**
  ```text
  1. AssertionError  [TC-FR02-017] 3rd consecutive failure should still attempt auth (401) before triggering lock
                     expected response to have status code 401 but got 403
                     at assertion:0 in test-script
  assertions: executed 22 | failed 1
  ```
- **Summary:** Demonstrates CI gate catching `BUG-01` (SUT locks after 2 attempts instead of 3), failing the job in 17s with artifact `newman-ci-report-3`.

![CI 1-Failing Run](../screenshots/ci_run_failing.png)

### 2.3 GitHub Actions History Overview
![GitHub Actions Overview](../screenshots/ci_actions_overview.png)
