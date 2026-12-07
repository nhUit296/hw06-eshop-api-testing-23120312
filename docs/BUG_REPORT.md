# Bug Report — EShop API Testing (HW06)

- **Student:** Thach Nhu (`23120312`)
- **SUT Target:** EShop Backend (`http://127.0.0.1:3000`, upstream commit `85af3ba875c88283615e22cb108f13e2fccaf0e9`)
- **GitHub Issues Page:** https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues
- **Total Genuine Bugs Reported:** **15** (`BUG-01` – `BUG-15`)

---

## 1. GitHub Issues Page Overview Screenshots

![GitHub Issues List](../screenshots/github_issues_list.png)

### Sample Issue Detail Pages with Attached Execution Evidence
![GitHub Issue #1 Detail](../screenshots/github_issue_1_detail.png)
![GitHub Issue #11 Detail](../screenshots/github_issue_11_detail.png)

---

## 2. Summary of Verified Bugs

| Bug ID | Severity | Feature / Endpoint | Bug Summary | Linked Test Cases | AI Missed? | GitHub Issue |
|---|---|---|---|---|---|---|
| **BUG-01** | Critical | `FR-02` `POST /api/login` | Failed login counter increments by `+2` instead of `+1`, locking account after 2 attempts | `TC-FR02-015, 016, 017, 018, 041` | Partially (counter delta added in audit/extend) | [#1](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/1) |
| **BUG-02** | High | `FR-02` `POST /api/login` | Account lockout duration is 180 seconds instead of SRS 30 seconds | `TC-FR02-021` | Yes (AI assumed 60s blocking sleep) | [#2](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/2) |
| **BUG-03** | Critical | `FR-02` / `SEC-01` | Login response `user` leaks plaintext `password` & `reset_token` (passwords stored plaintext) | `TC-FR02-026, 027, 036` | Partially (AI schema allowed extra keys) | [#3](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/3) |
| **BUG-04** | High | `FR-02` `POST /api/login` | Non-JSON body crashes with HTTP 500 HTML stack trace; missing 400 validation & uppercase email failure | `TC-FR02-005..013, 039, 040` | Yes (`039`, `040` extended) | [#4](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/4) |
| **BUG-05** | Medium | `FR-02` / `SEC-02` | Issued JWT lacks `exp` expiration claim (perpetual session token) | `TC-FR02-030` | Partially (audit added numeric `exp > iat`) | [#5](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/5) |
| **BUG-06** | Critical | `FR-08` `POST /api/checkout` | Server blindly trusts client `total_amount` (1 VND, 0, `-999999`, `null`, expired coupon bypass) | `TC-FR08-003..007, 013, 026, 027, 039, 044` | Yes (`039`, `044` cross-endpoint extended) | [#6](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/6) |
| **BUG-07** | High | `FR-08` `POST /api/checkout` | Shopping cart (`userCarts[userId]`) is not cleared after checkout | `TC-FR08-016, 018, 042` | Partially (`042` dual invariant extended) | [#7](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/7) |
| **BUG-08** | High | `FR-08` `POST /api/checkout` | Allows creating orders with an empty shopping cart (`[]`) | `TC-FR08-015, 018, 022` | No (caught in state transition) | [#8](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/8) |
| **BUG-09** | High | `FR-08` / `SEC-04` / `SEC-05` | Accepts blank/XSS `shipping_address` (`<img...>`) and SQL string in INTEGER column; 500 on non-JSON | `TC-FR08-008..010, 014, 031, 040, 043` | Yes (`040`, `043` extended) | [#9](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/9) |
| **BUG-10** | High | `FR-08` / `SEC-02` | `GET /api/orders/:id` lacks `authenticateToken` and ownership check (unauthenticated IDOR) | `TC-FR08-032` | Yes (AI tested positive owner flow) | [#10](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/10) |
| **BUG-11** | Critical | `FR-19` / `SEC-03` | Broken Access Control: normal `role='user'` can access `GET /api/admin/users` and delete Admin `id=1` | `TC-FR19-025, 026, 040, 041` | Partially (`040`, `041` extended) | [#11](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/11) |
| **BUG-12** | Critical | `FR-19` `DELETE /api/admin/users/:id` | Logged-in Admin can delete their own currently active account (`FR-19` violation) | `TC-FR19-016` | No (caught from SRS FR-19) | [#12](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/12) |
| **BUG-13** | Medium | `FR-19` `DELETE /api/admin/users/:id` | Returns `200 OK` for non-existent (`999999`), `0`, `-1`, `'abc'`, `1.5`, SQLi IDs; `POST` returns HTML 404 | `TC-FR19-003..007, 015, 029, 030, 037, 044` | Partially (`015` audited; `044` extended) | [#13](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/13) |
| **BUG-14** | High | `FR-19` `GET /api/admin/users` | Response omits `phone` column rendered in Web Admin Users table (`App.jsx:904`) | `TC-FR19-009, 033, 042` | Yes (omitted in `api_specification.md`) | [#14](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/14) |
| **BUG-15** | High | `FR-19` / `FR-08` | Deleted user's existing JWT stays active (`200 OK` on `/api/checkout` & `/api/users/me`); orphan order `user_name: null` | `TC-FR08-041, TC-FR19-039, 043` | Yes (all 3 extended cross-feature) | [#15](https://github.com/nhUit296/hw06-eshop-api-testing-23120312/issues/15) |

---

## 3. Detailed Bug Evidence Gallery

- **BUG-01 (`#1`)** — `backend/server.js:54` (`user.login_attempts + 2`)
  ![BUG-01](../screenshots/bugs/BUG-01.png)
- **BUG-02 (`#2`)** — `backend/server.js:57` (`Date.now() + 180000`)
  ![BUG-02](../screenshots/bugs/BUG-02.png)
- **BUG-03 (`#3`)** — `backend/server.js:52` (plaintext password & reset_token returned)
  ![BUG-03](../screenshots/bugs/BUG-03.png)
- **BUG-04 (`#4`)** — `backend/server.js:33` (500 HTML TypeError stack trace on non-JSON body)
  ![BUG-04](../screenshots/bugs/BUG-04.png)
- **BUG-05 (`#5`)** — `backend/server.js:51` (`jwt.sign` without `expiresIn`)
  ![BUG-05](../screenshots/bugs/BUG-05.png)
- **BUG-06 (`#6`)** — `backend/server.js:299-303` (client `total_amount` trusted blindly)
  ![BUG-06](../screenshots/bugs/BUG-06.png)
- **BUG-07 (`#7`)** — `backend/server.js:297-309` (`userCarts[userId]` not cleared)
  ![BUG-07](../screenshots/bugs/BUG-07.png)
- **BUG-08 (`#8`)** — `backend/server.js:297-309` (empty cart checkout succeeds)
  ![BUG-08](../screenshots/bugs/BUG-08.png)
- **BUG-09 (`#9`)** — `backend/server.js:299` (stored XSS, SQLite string in INTEGER, 500 crash)
  ![BUG-09](../screenshots/bugs/BUG-09.png)
- **BUG-10 (`#10`)** — `backend/server.js:344` (`GET /api/orders/:id` missing `authenticateToken`)
  ![BUG-10](../screenshots/bugs/BUG-10.png)
- **BUG-11 (`#11`)** — `backend/server.js:494,504` (missing `req.user.role === 'admin'`)
  ![BUG-11](../screenshots/bugs/BUG-11.png)
- **BUG-12 (`#12`)** — `backend/server.js:504` (admin self-deletion allowed)
  ![BUG-12](../screenshots/bugs/BUG-12.png)
- **BUG-13 (`#13`)** — `backend/server.js:505` (no `this.changes === 0` or ID validation)
  ![BUG-13](../screenshots/bugs/BUG-13.png)
- **BUG-14 (`#14`)** — `backend/server.js:496` (`phone` omitted from `SELECT`)
  ![BUG-14](../screenshots/bugs/BUG-14.png)
- **BUG-15 (`#15`)** — `backend/server.js:100,505,513` (orphaned JWT & dangling `user_name: null`)
  ![BUG-15](../screenshots/bugs/BUG-15.png)
