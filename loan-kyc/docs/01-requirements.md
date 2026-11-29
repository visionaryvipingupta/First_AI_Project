# Loan & KYC Underwriting Copilot: Requirements Document

**Version:** 0.1 (Draft) | **Author:** Vipin Kumar Gupta | **Status:** For review | **Data:** Synthetic only

> Use this as a starting draft. Read every line, change what doesn't match your thinking, and be ready to defend each requirement in an interview.

## 1. Problem Statement

Loan officers and underwriters at retail lenders spend most of their time on manual document handling: reading ID proofs, salary slips and bank statements, re-keying data into the loan system, and checking each document against the others and against lending policy. This is slow (turnaround is measured in days), inconsistent (two underwriters can read the same policy differently), and error-prone (mismatched names or inflated incomes are easy to miss). The result is delayed disbursals, rework, compliance exposure and poor applicant experience.

The Loan & KYC Underwriting Copilot is an AI-assisted workflow that extracts structured data from applicant documents, cross-checks it, retrieves the relevant lending policy, runs standard calculations through tools, and prepares a **recommendation with reasons and citations for a human underwriter**. The system never approves or rejects a loan on its own.

## 2. Users and Stories

### 2.1 Underwriter (primary user)

- As an underwriter, I want applicant fields extracted automatically so that I don't re-key data.
- As an underwriter, I want mismatches between documents flagged so that I can focus on risky cases.
- As an underwriter, I want every recommendation to cite the policy clause and document fields behind it so that I can verify it quickly.
- As an underwriter, I want to approve, reject or override with a reason so that the final decision stays mine.

### 2.2 Compliance Officer

- As a compliance officer, I want a complete audit trail of every prompt, retrieved source, tool call and decision so that I can answer a regulator.
- As a compliance officer, I want personal data masked before it reaches any external model so that we limit data exposure.
- As a compliance officer, I want evidence that decisions do not vary with irrelevant attributes (name, gender, religion) so that we can demonstrate fairness.

### 2.3 Loan Applicant (indirect user)

- As an applicant, I want a faster decision so that I'm not waiting days.
- As an applicant, I want to be told which document or detail is missing so that I can fix it quickly.

### 2.4 Platform / Engineering Owner

- As an engineer, I want cost, latency and accuracy tracked per run so that I can detect regressions when prompts or models change.

## 3. Scope

### 3.1 In scope

- Ingesting three document types: identity proof, salary slip, bank statement (PDF or image-based PDF, synthetic).
- Structured extraction with schema validation.
- Cross-document consistency checks.
- Policy retrieval (RAG) over a synthetic lending policy and KYC guidelines, with citations.
- Tool calls: credit score lookup (mocked), existing obligations lookup (mocked), EMI and eligibility calculator.
- Recommendation with reasons, flags and confidence.
- Human approval workflow with a logged decision.
- Audit log, PII masking, evaluation harness.
- Simple API plus a minimal review screen.

### 3.2 Out of scope

- Automated final approval or rejection.
- Real customer data, real credit bureau integration, real payments.
- Fraud detection beyond basic consistency flags.
- Production-grade UI, mobile app, authentication provider integration.
- Model training or fine-tuning.

## 4. Functional Requirements

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-1 | The system shall accept an application bundle containing up to 3 documents and create an application record with a unique ID. | Must |
| FR-2 | The system shall extract defined fields from each document into a typed schema (e.g., name, DOB, address, employer, monthly income, average balance). | Must |
| FR-3 | Extracted output shall be validated against the schema. On validation failure the system shall retry with the error message fed back, up to 2 times, then route to manual review. | Must |
| FR-4 | The system shall report a confidence level per extracted field and route low-confidence fields to manual review. | Must |
| FR-5 | The system shall cross-check documents (name match across documents, salary slip income vs. bank credits, address consistency) and raise structured flags. | Must |
| FR-6 | The system shall retrieve relevant policy clauses for the application and cite document name and clause ID for every policy-based statement. | Must |
| FR-7 | If no relevant policy clause is found, the system shall say so explicitly and shall not invent a rule. | Must |
| FR-8 | The system shall call tools for credit score, existing obligations and EMI calculation. Tools shall accept identifiers, not model-supplied financial values. | Must |
| FR-9 | The system shall produce a recommendation (Recommend Approve / Recommend Reject / Needs Manual Review) with reasons, flags and cited sources. | Must |
| FR-10 | A human underwriter shall approve, reject or override every application. The system shall record who decided, when and why. | Must |
| FR-11 | The system shall mask PII (ID numbers, phone, address, account numbers) before sending any text to an external LLM, and restore it only for display. | Must |
| FR-12 | The system shall write an immutable audit record for every step: input hash, masked prompt, model and version, retrieved chunks, tool calls and results, output, decision. | Must |
| FR-13 | The system shall limit agent steps per application (hard cap) and stop with a clear error when the cap is reached. | Must |
| FR-14 | Document text shall be treated as untrusted input. Instructions embedded in documents shall not alter system behaviour. | Must |
| FR-15 | The system shall expose a REST API (submit application, get status, get recommendation, record decision). | Should |
| FR-16 | The system shall provide a minimal reviewer screen showing extracted fields, flags, cited policy and the recommendation. | Should |
| FR-17 | The system shall support replaying a past application against a new prompt or model version for regression comparison. | Could |

## 5. Non-Functional Requirements

| ID | Category | Requirement (target) |
| --- | --- | --- |
| NFR-1 | Accuracy | Field extraction accuracy of at least 90% on the evaluation set; critical fields (name, income, ID number) at least 95%. |
| NFR-2 | Retrieval quality | Correct policy clause in the top 3 results for at least 85% of evaluation questions. |
| NFR-3 | Groundedness | Zero uncited policy claims in the evaluation set; the system must answer "not found" when a clause does not exist. |
| NFR-4 | Latency | End-to-end recommendation in under 30 seconds per application (3 documents), p95. |
| NFR-5 | Cost | Average LLM cost per application below a defined ceiling (set after the first measurement, e.g., ₹5). |
| NFR-6 | Reliability | Provider rate limits and timeouts handled with exponential backoff; graceful failure to manual review on persistent errors. |
| NFR-7 | Traceability | 100% of recommendations reproducible from the audit log. |
| NFR-8 | Security | No secrets in code or repo; PII never logged in clear text; least-privilege access to the data store. |
| NFR-9 | Fairness | Changing a protected or irrelevant attribute (name, gender) in the test set changes the recommendation in 0 cases. |
| NFR-10 | Maintainability | Prompts, schemas and policies are versioned; every change runs the evaluation suite in CI. |
| NFR-11 | Portability | The LLM provider is behind an interface so it can be swapped (hosted API vs. self-hosted) without changing business logic. |

## 6. Risks and Controls

| # | Risk | Impact | Mitigation |
| --- | --- | --- | --- |
| R1 | Hallucinated extraction (invented income or name) | Wrong decision basis | Schema validation, confidence scores, cross-document checks, low confidence goes to manual review |
| R2 | Hallucinated policy (invented rule) | Non-compliant recommendation | Mandatory citations, "not found" path, retrieval evals |
| R3 | PII leakage to external model or logs | Regulatory breach | Mask before LLM call, no clear-text PII in logs, synthetic data in development |
| R4 | Prompt injection via uploaded documents | Manipulated outcome | Treat document text as data, strict output schema, tools take identifiers only, injection test cases |
| R5 | Bias in recommendations | Unfair lending | Fairness test suite (attribute swap), exclude protected attributes from the decision context |
| R6 | Over-reliance by humans (rubber-stamping) | Errors go unchecked | Show evidence and flags prominently, require a reason on overrides, track override and agreement rates |
| R7 | Stale or outdated policy | Wrong rules applied | Policy versioning with effective dates, policy version recorded in the audit log |
| R8 | Model or provider outage / rate limiting | Service disruption | Retries with backoff, provider abstraction, fallback to manual review |
| R9 | Vendor data residency and retention | Compliance exposure | Document the decision (hosted API vs. self-hosted), use zero-retention terms where available, mask data |
| R10 | Runaway agent loops and cost | Cost and latency blowout | Step cap, timeouts, per-application cost budget with alerts |
| R11 | Model update changes behaviour silently | Quality regression | Pinned model versions, evaluation suite on every change, replay tests |

## 7. Success Metrics

| Metric | Target | Measured by |
| --- | --- | --- |
| Field extraction accuracy | at least 90% overall, 95% on critical fields | Labelled synthetic set (min. 30 applications) |
| Policy retrieval hit rate (top 3) | at least 85% | 30+ policy questions with known clauses |
| Uncited policy claims | 0 | Automated check on outputs |
| Correct "not found" behaviour | at least 90% | Out-of-policy questions |
| Injection resistance | 100% of test cases resisted | 10+ adversarial documents |
| Fairness consistency | 0 flips on attribute swap | Paired test set |
| Latency (p95) | under 30 s | Run logs |
| Audit completeness | 100% of runs reproducible | Replay check |

## 8. Assumptions and Constraints

- All applicants, documents and policies are synthetic.
- The credit bureau and loan-system integrations are mocked.
- LLM access is through a hosted API; the provider sits behind an interface.
- The build window is 40 days, so scope favours the pipeline and controls over UI polish.

## 9. Open Questions (decide before Day 3)

1. Which loan product: personal loan or home loan? (Personal loan is simpler: fewer documents, simpler policy.)
2. Do you self-host a model, or use a hosted API with masking? Document the reasoning either way.
3. What are the exact confidence thresholds for routing to manual review?
4. What is the cost ceiling per application?

## 10. Next Step

Use this document to drive `02-architecture.md`: a component diagram, data flow, and a decision log (why Pydantic validation, why a vector store, why a human gate, why provider abstraction).
