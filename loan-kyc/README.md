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
## How to run

All commands run from the `loan-kyc/` folder.

1. Create a virtual environment and install packages:
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt

2. Create a `.env` file in `loan-kyc/` (never commit it):
   GROQ_API_KEY=your_key_here

3. Extract one slip:
   python -m src.run_one data\Synthetic_data\salary_slips\slip_001.txt

4. Run the eval on all 30 slips:
   python -m eval.eval_extraction

5. Run the API:
   python -m uvicorn api.api:app --reload
   Open http://127.0.0.1:8000/docs