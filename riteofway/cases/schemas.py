"""
RiteOfWay Case Management Schemas.
"""
from typing import Optional, List, Literal
from datetime import datetime, date
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel
from riteofway.api.schemas import ForumDecision

class CaseStatus(str, Enum):
    INTAKE = "intake"
    DOCUMENTS_PENDING = "documents_pending"
    READY_TO_FILE = "ready_to_file"
    FILED = "filed"
    AWAITING_RESPONSE = "awaiting_response"
    ESCALATING = "escalating"
    UNDER_NEGOTIATION = "under_negotiation"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"
    WITHDRAWN = "withdrawn"

class OppositeParty(BaseModel):
    name: str
    address: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    gstin: Optional[str]

class CaseDocument(BaseModel):
    document_id: str
    document_type: str
    file_path: str
    uploaded_at: datetime

class GeneratedDocument(BaseModel):
    document_id: str
    document_type: str
    file_path: str
    generated_at: datetime
    is_filed: bool = False

class CaseResolution(BaseModel):
    resolved_at: datetime
    resolution_type: Literal["refund_issued", "service_restored", "compensation_paid", "other"]
    amount_recovered: Optional[Decimal]
    notes: str

class StatusCheck(BaseModel):
    check_id: str
    case_id: str
    checked_at: datetime
    portal_status: str
    internal_status: CaseStatus

class FilingRecord(BaseModel):
    filing_id: str
    case_id: str
    filed_at: datetime
    forum: str
    portal: str
    filing_method: Literal["automated", "manual_assisted", "manual"]
    case_number: Optional[str]
    confirmation_screenshot: Optional[str]
    filing_fee_paid: Optional[Decimal]
    next_escalation_date: date
    status: Literal["pending", "acknowledged", "under_review", "resolved", "dismissed"]

class EscalationTimer(BaseModel):
    timer_id: str
    case_id: str
    escalation_level: int
    trigger_date: date
    status: Literal["pending", "triggered", "cancelled"]
    triggered_at: Optional[datetime]
    result: Optional[str]

class GrievanceCase(BaseModel):
    case_id: str
    user_id: str
    created_at: datetime
    status: CaseStatus
    grievance_type: str
    forum_decision: ForumDecision
    opposite_party: OppositeParty
    claim_amount: Optional[Decimal]
    grievance_description: str
    structured_facts: List[str]
    uploaded_documents: List[CaseDocument]
    generated_documents: List[GeneratedDocument]
    filing_records: List[FilingRecord]
    escalation_timers: List[EscalationTimer]
    status_checks: List[StatusCheck]
    resolution: Optional[CaseResolution]
    total_days_active: int
    current_escalation_level: int
    user_language: str
