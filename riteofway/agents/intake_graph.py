"""
RiteOfWay Intake Graph.
Orchestrates the LLM routing and missing document checklist generation.
"""
from typing import Dict, Any, List
from typing_extensions import TypedDict
from loguru import logger
from langgraph.graph import StateGraph, END

from riteofway.classification.forum_router import ForumRouter
from riteofway.api.schemas import ForumDecision, ForumType

class IntakeState(TypedDict):
    case_id: str
    user_id: str
    narrative: str
    forum_decision: ForumDecision
    missing_documents: List[str]
    ready_for_drafting: bool

class IntakeGraph:
    def __init__(self):
        self.router = ForumRouter()
        
    async def classify_forum(self, state: IntakeState) -> Dict[str, Any]:
        logger.info(f"Node: Classify Forum for {state['case_id']}")
        decision = await self.router.route_grievance(state["narrative"])
        return {"forum_decision": decision}

    async def generate_checklist(self, state: IntakeState) -> Dict[str, Any]:
        logger.info(f"Node: Generate Checklist for {state['case_id']}")
        decision = state["forum_decision"]
        
        # In MVP, we mock the document extraction based on forum
        docs = []
        if decision.primary_forum == "CONSUMER":
            docs = ["Purchase Invoice", "Copy of Legal Notice (if sent)"]
        elif decision.primary_forum == "EPFO":
            docs = ["UAN Card", "Aadhaar Copy"]
        elif decision.primary_forum == "RTI":
            docs = ["ID Proof (Aadhaar/PAN)"]
            
        return {
            "missing_documents": docs,
            "ready_for_drafting": len(docs) == 0 # False if docs are missing
        }

    def build(self) -> StateGraph:
        workflow = StateGraph(IntakeState)
        
        # Nodes
        workflow.add_node("classify", self.classify_forum)
        workflow.add_node("checklist", self.generate_checklist)
        
        # Edges
        workflow.set_entry_point("classify")
        workflow.add_edge("classify", "checklist")
        
        # Conditional edge: if we need docs, stop and return to user.
        # If ready, we would route to the Filing Graph (mocked as END here)
        workflow.add_edge("checklist", END)
        
        return workflow.compile()
