# Loan & KYC Underwriting Copilot (synthetic data only)

An assistant that helps a human loan underwriter review applicant
documents. It extracts fields, cross-checks them, and routes uncertain
cases to manual review. It never makes the final decision.

## Status

Work in progress (Day 3 of 40). Currently built:
- Salary slip extraction with field-level confidence
- Verification layer: evidence check, arithmetic check, injection detection
- Routing: auto vs manual_review, with reasons
- Eval runner on 30 synthetic slips

Not built yet: ID proof and bank statement extraction, policy RAG,
agent with tools, audit log, PII masking.

## Safety principle

The model extracts. Plain Python verifies. A human decides.