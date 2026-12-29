
from langgraph.graph import StateGraph, START, END

from app.agent.state import LoanAgentState

from app.agent.nodes import (
    retrieve_application_node,
    financial_assessment_node,
    document_analysis_node,
    prepare_summary_node,
    application_not_found_node,
    ai_analysis_node
)


def route_after_retrieval(state: LoanAgentState):
    if state.get("application") is None:
        return "not_found"

    return "found"


def build_loan_agent():

    builder = StateGraph(LoanAgentState)

    # Register nodes
    builder.add_node(
        "retrieve_application",
        retrieve_application_node
    )

    builder.add_node(
        "financial_assessment",
        financial_assessment_node
    )

    builder.add_node(
        "document_analysis",
        document_analysis_node
    )

    builder.add_node(
        "prepare_summary",
        prepare_summary_node
    )

    builder.add_node(
        "application_not_found",
        application_not_found_node
    )

    # Starting point
    builder.add_edge(
        START,
        "retrieve_application"
    )

    # Check whether the application exists
    builder.add_conditional_edges(
        "retrieve_application",
        route_after_retrieval,
        {
            "found": "financial_assessment",
            "not_found": "application_not_found"
        }
    )

    # Successful application workflow
    builder.add_edge("financial_assessment", "document_analysis")
    builder.add_edge("document_analysis", "ai_analysis")
    builder.add_edge("ai_analysis", "prepare_summary")

    builder.add_edge(
        "prepare_summary",
        END
    )

    # Application not found workflow
    builder.add_edge(
        "application_not_found",
        END
    )

    builder.add_node("ai_analysis", ai_analysis_node)

    return builder.compile()


loan_agent = build_loan_agent()
