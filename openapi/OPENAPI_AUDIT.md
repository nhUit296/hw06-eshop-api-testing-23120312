# OpenAPI Specification Conversion & Human Audit

- **File:** [eshop-openapi.yaml](eshop-openapi.yaml)
- **Source Documents:** `sut/api_specification.md`, `sut/SRS.md`, `frontend-admin/src/App.jsx`
- **Auditor:** Thach Nhu (`23120312`)
- **Date:** 2026-12-07

## Audit Findings & Corrections Made to AI-Converted OpenAPI Draft

| # | Area | AI Draft Issue | Audit Classification | Human Correction Applied |
|---|---|---|---|---|
| 1 | `POST /api/login` (`PublicUser`) | AI draft omitted `additionalProperties: false` and allowed raw DB fields (`password`, `reset_token`) by default | **INCOMPLETE** | Added `additionalProperties: false` and documented explicit exclusion of `password` and `reset_token` per `SEC-01` / `SEC-07`. |
| 2 | `POST /api/checkout` Status Code | AI generated `201 Created` based on generic REST convention | **INVALID** | Corrected to `200 OK` matching `sut/api_specification.md` and added `CheckoutRequest.total_amount` note enforcing server-side recalculation per `SRS FR-08`. |
| 3 | `GET /api/orders/{id}` Security | AI left `security` unset because `backend/server.js` lacked `authenticateToken` | **INVALID** | Added `security: [{ BearerAuth: [] }]` and `401` response matching `api_specification.md` §4 header rule and `SEC-02`. |
| 4 | `GET /api/admin/users` Schema | `api_specification.md` §6.1 did not specify fields; AI omitted `phone` | **INCOMPLETE** | Cross-checked `frontend-admin/src/App.jsx` line 904 (`Số ĐT` column) and added required `phone` field to `AdminUserSummary`. |
| 5 | `DELETE /api/admin/users/{id}` Responses | AI only defined `200` and `401`, omitting `400`/`403`/`404` | **INCOMPLETE** | Added `400` (invalid ID / self-delete), `403` (non-admin RBAC per `SEC-03` / self-delete per `FR-19`), and `404` (user not found). |
| 6 | Undocumented Endpoint | AI missed `POST /api/coupon-usage` because it was absent from `api_specification.md` | **INCOMPLETE** | Added `/api/coupon-usage` with note flagging documentation drift between `api_specification.md` and SUT implementation. |
