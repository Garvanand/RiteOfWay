"""
RiteOfWay Pydantic Schemas.
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum

class ForumType(str, Enum):
    CONSUMER = "CONSUMER"
    EPFO = "EPFO"
    RTI = "RTI"
    REJECT = "REJECT"

class CaseStatus(str, Enum):
    INTAKE = "INTAKE"
    DRAFTING = "DRAFTING"
    FILED = "FILED"
    ESCALATED = "ESCALATED"
    RESOLVED = "RESOLVED"

# ==========================================
# INTAKE SCHEMAS
# ==========================================

class GrievanceIntakeRequest(BaseModel):
    user_id: str
    narrative: str
    source_agent: Optional[str] = "user" # e.g., 'GhostCFO', 'MeshMed'

class IntakeReport(BaseModel):
    case_id: str
    assigned_forum: ForumType
    respondent_name: str
    missing_documents: List[str]
    estimated_filing_fee_inr: int
    next_steps: str

# ==========================================
# FILING & ESCALATION SCHEMAS
# ==========================================

class FilingReceipt(BaseModel):
    filing_id: str
    portal_reference_id: str
    document_pdf_path: str
    filed_at: datetime
    next_escalation_date: Optional[datetime]

class EscalationTrigger(BaseModel):
    escalation_id: str
    case_id: str
    escalation_type: str
    triggered_at: datetime

# ==========================================
# CLASSIFICATION & FORUM ROUTING SCHEMAS
# ==========================================

from datetime import date

class EscalationLevel(BaseModel):
    tier: int
    forum_name: str
    trigger_condition: str  # e.g., 'No response in 30 days'

class LimitationStatus(BaseModel):
    is_within_limitation: Optional[bool]
    limitation_period_years: int
    cause_of_action_date: Optional[date]  # if provided by user
    days_remaining: Optional[int]
    condonation_possible: bool            # can late filing be excused?
    condonation_note: str

class ForumDecision(BaseModel):
    grievance_type: str
    primary_forum: str
    primary_forum_portal: str
    jurisdiction_rationale: str
    claim_amount_category: Optional[str]  # for consumer court tier
    limitation_status: LimitationStatus
    pre_filing_requirements: List[str]    # mandatory steps before filing
    filing_fee_estimate: Optional[str]
    estimated_resolution_weeks: str       # honest estimate
    escalation_hierarchy: List[EscalationLevel]
    alternative_forums: List[str]         # other options if primary fails
    warning_flags: List[str]              # "may be time-barred", "needs lawyer"
    confidence: float
