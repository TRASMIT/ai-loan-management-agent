
import asyncio

from app.agent.workflow import loan_agent


async def run_agent(customer_id, uploaded_file=None):

    initial_state = {
        "customer_id": customer_id,
        "application": None,
        "financial_assessment": None,
        "uploaded_file": uploaded_file,
        "document_results": None,
        "issues": [],
        "human_review_required": False,
        "final_summary": None,
        "ai_analysis": None,
    }

    result = await loan_agent.ainvoke(initial_state)

    return result


if __name__ == "__main__":
    result = asyncio.run(run_agent("C001"))

    print("\n============= AGENT RESULT =============\n")

    print(result["final_summary"])

    print("\n============= GEMINI ANALYSIS =============\n")

    print(result.get("ai_analysis"))

    print("\n============= ISSUES =============\n")

    print(result["issues"])

    print(
        "\nHuman Review Required:",
        result["human_review_required"]
    )
