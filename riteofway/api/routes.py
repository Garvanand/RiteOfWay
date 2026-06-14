"""
RiteOfWay FastAPI Router.
Handles intake from users or other AgentOS agents.
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from loguru import logger
import uuid

from riteofway.api.schemas import GrievanceIntakeRequest, IntakeReport, ForumType

router = APIRouter(prefix="/v1/riteofway", tags=["Legal Execution"])

# Mock shared memory update
def update_agentos_memory(user_id: str, case_id: str, forum: str):
    key = f"agentOS:memory:legal:{user_id}"
    logger.info(f"Updated shared memory {key} -> Added active dispute {case_id} ({forum})")

@router.post("/intake", response_model=IntakeReport)
async def intake_grievance(req: GrievanceIntakeRequest, bg_tasks: BackgroundTasks):
    """
    Primary intake endpoint. 
    Accepts natural language grievances from users, GhostCFO, or MeshMed.
    """
    logger.info(f"Received grievance from {req.source_agent} for user {req.user_id}")
    
    # In Hour 2, this will be replaced by the LangGraph Intake Pipeline
    # which uses LLAMA-3.3-70b to classify and extract facts.
    
    mock_case_id = str(uuid.uuid4())
    
    # Mock classification logic
    if "pf" in req.narrative.lower() or "uan" in req.narrative.lower():
        forum = ForumType.EPFO
        respondent = "EPFO Regional Office"
        docs = ["UAN Number", "Aadhaar Card"]
        fee = 0
    elif "information" in req.narrative.lower() or "rti" in req.narrative.lower():
        forum = ForumType.RTI
        respondent = "Public Information Officer"
        docs = ["ID Proof"]
        fee = 10
    else:
        forum = ForumType.CONSUMER
        respondent = "E-Commerce Vendor (TBD)"
        docs = ["Purchase Invoice", "Communication History"]
        fee = 500

    report = IntakeReport(
        case_id=mock_case_id,
        assigned_forum=forum,
        respondent_name=respondent,
        missing_documents=docs,
        estimated_filing_fee_inr=fee,
        next_steps="Please upload the missing documents to proceed with drafting the legal complaint."
    )
    
    # Update global AgentOS legal memory asynchronously
    bg_tasks.add_task(update_agentos_memory, req.user_id, mock_case_id, forum.value)
    
    return report

@router.get("/case/{case_id}/status")
async def get_case_status(case_id: str):
    """Check the current status and next escalation date of a filed case."""
    return {
        "case_id": case_id,
        "status": "FILED",
        "portal_status": "Under Processing",
        "next_escalation_date": "2026-07-04T00:00:00Z"
    }
