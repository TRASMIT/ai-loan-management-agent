
from app.agent.llm_client import generate_llm_response

prompt = """
You are an assistant helping a loan officer.

A borrower's DTI ratio is 37.25%.

Explain:
1. What this ratio means.
2. Why it matters.
3. What additional information a loan officer should examine.

Do not approve or reject the loan.
Do not invent borrower information.
"""

response = generate_llm_response(prompt)

print("\n========== LLM CLIENT TEST ==========\n")
print(response)
