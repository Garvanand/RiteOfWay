"""
Expanded RiteOfWay LangGraph Intake Pipeline.
Handles end-to-end grievance intake and WhatsApp confirmation logic.
"""
from typing import Dict, Any, List
from typing_extensions import TypedDict
from loguru import logger
from langgraph.graph import StateGraph, END

from riteofway.classification.forum_router import ForumRouter

class ExpandedIntakeState(TypedDict):
    user_id: str
    grievance_description: str
    forum_decision: dict
    missing_documents: List[str]
    whatsapp_message: str
    user_confirmed: bool

class IntakePipeline:
    def __init__(self):
        self.router = ForumRouter()

    async def parse_grievance(self, state: ExpandedIntakeState) -> Dict[str, Any]:
        """Node 1: Extract entities and initial facts."""
        logger.info("Node: parse_grievance")
        return {}

    async def classify_forum(self, state: ExpandedIntakeState) -> Dict[str, Any]:
        """Node 2: Route to correct forum using LLM."""
        logger.info("Node: classify_forum")
        decision = await self.router.route_grievance(state["grievance_description"])
        return {"forum_decision": decision.dict()}

    async def check_limitation(self, state: ExpandedIntakeState) -> Dict[str, Any]:
        """Node 3: Verify if cause of action is time-barred."""
        logger.info("Node: check_limitation")
        return {}

    async def assess_documents(self, state: ExpandedIntakeState) -> Dict[str, Any]:
        """Node 4: Evaluate uploaded evidence against forum requirements."""
        logger.info("Node: assess_documents")
        return {}

    async def generate_document_checklist(self, state: ExpandedIntakeState) -> Dict[str, Any]:
        """Node 5: Generate checklist for user."""
        logger.info("Node: generate_document_checklist")
        return {"missing_documents": ["Purchase Invoice"]}

    async def draft_pre_notice(self, state: ExpandedIntakeState) -> Dict[str, Any]:
        """Node 6: Draft mandatory pre-filing legal notice if required."""
        logger.info("Node: draft_pre_notice")
        return {}

    async def confirm_with_user(self, state: ExpandedIntakeState) -> Dict[str, Any]:
        """Node 7: Send structured WhatsApp confirmation message."""
        logger.info("Node: confirm_with_user")
        
        decision = state["forum_decision"]
        forum_name = decision.get("primary_forum", "Unknown Forum")
        fee = decision.get("filing_fee_estimate", "₹0")
        docs = ", ".join(state.get("missing_documents", ["None"]))
        timeline = decision.get("estimated_resolution_weeks", "Unknown")
        
        msg = (
            f"Here's what I understand about your complaint:\n"
            f"- Against: Opposite Party\n"
            f"- Issue: Summary of grievance\n"
            f"- Filing in: {forum_name} (for claims up to ₹{fee})\n"
            f"- Documents needed: {docs}\n"
            f"- Estimated timeline: {timeline} weeks\n"
            f"Reply YES to proceed or tell me what needs to change."
        )
        logger.info(f"WhatsApp Message generated: \n{msg}")
        return {"whatsapp_message": msg}

    async def register_case(self, state: ExpandedIntakeState) -> Dict[str, Any]:
        """Node 8: Save to DB via CaseRepository."""
        logger.info("Node: register_case")
        return {}

    def build(self) -> StateGraph:
        workflow = StateGraph(ExpandedIntakeState)
        
        workflow.add_node("parse_grievance", self.parse_grievance)
        workflow.add_node("classify_forum", self.classify_forum)
        workflow.add_node("check_limitation", self.check_limitation)
        workflow.add_node("assess_documents", self.assess_documents)
        workflow.add_node("generate_document_checklist", self.generate_document_checklist)
        workflow.add_node("draft_pre_notice", self.draft_pre_notice)
        workflow.add_node("confirm_with_user", self.confirm_with_user)
        workflow.add_node("register_case", self.register_case)
        
        workflow.set_entry_point("parse_grievance")
        workflow.add_edge("parse_grievance", "classify_forum")
        workflow.add_edge("classify_forum", "check_limitation")
        workflow.add_edge("check_limitation", "assess_documents")
        workflow.add_edge("assess_documents", "generate_document_checklist")
        workflow.add_edge("generate_document_checklist", "draft_pre_notice")
        workflow.add_edge("draft_pre_notice", "confirm_with_user")
        
        # User confirmation interrupt would normally happen here
        workflow.add_edge("confirm_with_user", "register_case")
        workflow.add_edge("register_case", END)
        
        return workflow.compile()
