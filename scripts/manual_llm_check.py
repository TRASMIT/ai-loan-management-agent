from app.agent.llm_client import generate_llm_response

prompt = """
Explain these loan assessment results:

Applicant: Rahul
Monthly income: ₹50,000
Monthly expenses: ₹15,000
Existing EMI: ₹8,000
Proposed EMI: ₹10,623.52
Debt-to-income ratio: 37.25%

Preliminary financial checks: PASSED
Document validation: PASSED
Document discrepancies: NONE

Explain the results to a loan officer.
Do not make a loan approval decision.
"""

result = generate_llm_response(prompt)

print("\n=========== LLM RESPONSE =============\n")
print(result)