"""
RiteOfWay AgentOS Integration Layer.
Handles inter-agent communication, memory schema, and case ingestion from other agents.
"""
import httpx
from datetime import datetime
from typing import List, Dict, Any, Optional
from decimal import Decimal
from loguru import logger
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel

router = APIRouter(prefix="/v1/agentOS/legal", tags=["AgentOS-Legal"])

# ==========================================
# SCHEMAS
# ==========================================

class LegalMemoryContext(BaseModel):
    updated_at: datetime
    active_cases: int
    case_types: List[str]
    oldest_active_case_days: int
    has_pending_escalation: bool
    pending_escalation_days: int
    resolved_cases_count: int
    total_amount_recovered: Decimal
    pending_legal_notices: int
    has_time_sensitive_filing: bool

class CaseSubmission(BaseModel):
    user_id: str
    grievance_type: str
    context: Dict[str, Any]
    evidence_package_url: Optional[str]
    agent_id: str

class CaseSummary(BaseModel):
    case_id: str
    grievance_type: str
    status: str
    claim_amount: Decimal
    total_days_active: int

class DocumentPackage(BaseModel):
    type: str
    url: str
    description: str

class DocumentSubmission(BaseModel):
    case_id: str
    documents: List[DocumentPackage]

# ==========================================
# INBOUND ENDPOINTS
# ==========================================

@router.post("/submit")
async def submit_case(submission: CaseSubmission, background_tasks: BackgroundTasks):
    """
    Called by GhostCFO or MeshMed to automatically initiate legal execution.
    """
    logger.info(f"Received legal case submission from agent: {submission.agent_id}")
    # Mock case creation
    case_id = f"case_{submission.user_id}_new"
    
    # In real app, we trigger the LangGraph Intake Pipeline in background
    # background_tasks.add_task(trigger_intake, case_id)
    
    return {"status": "accepted", "case_id": case_id}

@router.get("/context/{user_id}", response_model=LegalMemoryContext)
async def get_legal_context(user_id: str):
    """
    Returns the shared memory object.
    Used by NexusOps/SoulMap to gauge user's legal stress.
    """
    logger.info(f"Retrieving legal context for {user_id}")
    # Mock DB hit
    return LegalMemoryContext(
        updated_at=datetime.utcnow(),
        active_cases=2,
        case_types=["consumer_complaint", "epfo_grievance"],
        oldest_active_case_days=23,
        has_pending_escalation=True,
        pending_escalation_days=3,
        resolved_cases_count=4,
        total_amount_recovered=Decimal("47500.00"),
        pending_legal_notices=1,
        has_time_sensitive_filing=False
    )

@router.get("/cases/{user_id}", response_model=List[CaseSummary])
async def get_user_cases(user_id: str):
    """
    Returns list of case summaries (used by GhostCFO to track legal expense vs recovery).
    """
    logger.info(f"Retrieving case summaries for {user_id}")
    return [
        CaseSummary(
            case_id="case_1", 
            grievance_type="unpaid_invoice", 
            status="FILED", 
            claim_amount=Decimal("15000.00"), 
            total_days_active=12
        )
    ]

@router.post("/document_package")
async def receive_document_package(payload: DocumentSubmission):
    """
    Called by MeshMed to dump medical evidence for an insurance case.
    """
    logger.info(f"Received document package for case {payload.case_id} containing {len(payload.documents)} files.")
    # Async download and attach to CaseDocument table
    return {"status": "success", "message": "Documents attached to case."}

# ==========================================
# OUTBOUND INTER-AGENT CALLS
# ==========================================

async def notify_ghostcfo_expense(user_id: str, amount: Decimal, description: str):
    """GhostCFO records the filing fee as an expense."""
    logger.info(f"Notifying GhostCFO of legal expense: ₹{amount}")
    async with httpx.AsyncClient() as client:
        try:
            await client.post(
                "http://ghostcfo:8001/v1/agentOS/financial/expense_recorded",
                json={
                    "user_id": user_id,
                    "amount": float(amount),
                    "category": "legal",
                    "description": description
                }
            )
        except Exception as e:
            logger.warning(f"Failed to reach GhostCFO: {e}")

async def notify_ghostcfo_recovery(user_id: str, amount: Decimal, description: str):
    """GhostCFO records the case settlement amount as income."""
    logger.info(f"Notifying GhostCFO of legal recovery: ₹{amount}")
    async with httpx.AsyncClient() as client:
        try:
            await client.post(
                "http://ghostcfo:8001/v1/agentOS/financial/income_recorded",
                json={
                    "user_id": user_id,
                    "amount": float(amount),
                    "category": "legal_recovery",
                    "description": description
                }
            )
        except Exception as e:
            logger.warning(f"Failed to reach GhostCFO: {e}")

async def request_meshmed_evidence(user_id: str, claim_id: str):
    """Requests the full clinical evidence package from MeshMed."""
    logger.info(f"Requesting MeshMed evidence package for user {user_id}, claim {claim_id}")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"http://meshmed:8003/v1/agentOS/health/claim_evidence_package",
                params={"user_id": user_id, "claim_id": claim_id}
            )
            return response.json()
        except Exception as e:
            logger.warning(f"Failed to reach MeshMed: {e}")
            return None
