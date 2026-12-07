# AI-Driven API Test Generator — Architecture & Pseudocode

- **Author:** Thach Nhu (`23120312`)
- **Bloom-AI Target:** G9.5 (Create)
- **Skill Location:** [agent-skill/eshop-api-testgen/SKILL.md](eshop-api-testgen/SKILL.md)
- **Executable Script:** [agent-skill/eshop-api-testgen/scripts/generate_api_tests.py](eshop-api-testgen/scripts/generate_api_tests.py)

## 1. Design Decisions (Human-Authored Architecture)
1. **Separation of Parsing vs. Generation vs. Audit**: Raw LLM prompts hallucinate status codes (`201` instead of `200`), omit cross-endpoint invariants, and ignore implicit UI contracts (like `phone` in Admin UI). Therefore, the architecture first normalizes `api_specification.md` + `SRS.md` into an audited OpenAPI 3.0 YAML model, then runs four deterministic + LLM-guided generators (Domain Partition, State Transition, Security `SEC-01..07`, Schema Contract), and finally passes outputs through a mandatory **Human Audit Gate** before emitting Newman-executable Postman collections.
2. **Mandatory Telemetry Header**: Collection-level Pre-request injection guarantees `X-Student-Id: 23120312` on every HTTP call and `pm.sendRequest` helper.
3. **Cross-Endpoint State Verification**: For stateful endpoints (`FR-02` lockout counter, `FR-08` checkout cart clearing & total recalculation, `FR-19` deleted-user session invalidation), the generator attaches `pm.sendRequest` post-condition probes to verify real persisted DB state rather than relying solely on HTTP status codes.

## 2. Formal Pseudocode (`pseudocode.md`)
```text
ALGORITHM GenerateAndAuditAPITests(apiSpecMd, srsMd, targetEndpoint, studentId)
  INPUT:
    apiSpecMd      // Markdown API specification (sut/api_specification.md)
    srsMd          // System Requirements Spec with FR-* and SEC-01..07 (sut/SRS.md)
    targetEndpoint // Target API feature (e.g., FR-02 POST /api/login)
    studentId      // "23120312"
  OUTPUT:
    auditedSuite   // Audited test cases (JSON + Excel)
    postmanBundle  // Runnable Postman Collection + Environment + CSV

  BEGIN
    // Phase 1: Specification Parsing & Normalization
    openApiModel <- ConvertAndAuditOpenAPI(apiSpecMd, srsMd)
    opSpec       <- ExtractOperation(openApiModel, targetEndpoint)
    secRules     <- ExtractSecurityRequirements(srsMd, "SEC-01" .. "SEC-07")
    fsmRules     <- ExtractStateMachine(srsMd, targetEndpoint)

    // Phase 2: Step-by-Step 4-Pillar Test Generation (target >= 35 cases)
    domainCases  <- GenerateDomainPartitionsAndBVA(opSpec.requestSchema, opSpec.params)
    stateCases   <- GenerateStateTransitions(fsmRules)          // valid + forbidden paths
    secCases     <- InjectSecurityVectors(opSpec, secRules)     // SQLi, XSS, IDOR, RBAC, JWT
    schemaCases  <- BuildAjvSchemaTests(opSpec.responses)       // strict negative field bans
    rawSuite     <- domainCases U stateCases U secCases U schemaCases

    // Phase 3: Mandatory Human Audit & Extension Gate
    auditedSuite <- []
    FOR EACH tc IN rawSuite DO
      status <- HumanClassify(tc, opSpec, srsMd) // VALID | INVALID | INCOMPLETE
      IF status IN {"INVALID", "INCOMPLETE"} THEN
        tc <- ApplyHumanCorrection(tc, srsMd)
      END IF
      APPEND tc TO auditedSuite
    END FOR

    extendedCases <- AddHumanCrossEndpointAndEdgeCases(targetEndpoint, srsMd) // >= 5 cases
    auditedSuite  <- auditedSuite U extendedCases

    // Phase 4: Postman Synthesis & Newman Execution
    postmanBundle <- CompilePostmanCollection(auditedSuite, header={"X-Student-Id": studentId})
    execReport    <- RunNewmanAgainstSUT("http://127.0.0.1:3000", postmanBundle)
    bugs          <- ExtractFailuresToGitHubIssues(execReport)

    RETURN auditedSuite, postmanBundle, execReport, bugs
  END
```
