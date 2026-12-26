
from langgraph.graph import StateGraph, START, END

from app.graph.state import CodeAuditState

from app.agents.security_agent import security_agent
from app.agents.bug_agent import bug_agent
from app.agents.quality_agent import quality_agent
from app.agents.verification_agent import verification_agent


def build_audit_workflow():
    """Build the LangGraph code-auditing workflow."""

    workflow = StateGraph(CodeAuditState)

    # Register agents as workflow nodes
    workflow.add_node("security_agent", security_agent)
    workflow.add_node("bug_agent", bug_agent)
    workflow.add_node("quality_agent", quality_agent)
    workflow.add_node("verification_agent", verification_agent)

    # Define execution order
    workflow.add_edge(START, "security_agent")
    workflow.add_edge("security_agent", "bug_agent")
    workflow.add_edge("bug_agent", "quality_agent")
    workflow.add_edge("quality_agent", "verification_agent")
    workflow.add_edge("verification_agent", END)

    return workflow.compile()


# Compiled workflow instance
audit_workflow = build_audit_workflow()
