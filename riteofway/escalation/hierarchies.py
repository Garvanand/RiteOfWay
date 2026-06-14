"""
RiteOfWay Escalation Hierarchies.
Defines the automatic bureaucratic pressure pathways for different legal forums.
"""
from pydantic import BaseModel
from typing import Optional, List

class EscalationLevel(BaseModel):
    level: int
    name: str
    wait_days: int
    action: str
    next_action: Optional[str] = None
    document_type: Optional[str] = None
    purpose: Optional[str] = None

ESCALATION_HIERARCHIES = {
    "CONSUMER": [
        EscalationLevel(
            level=1,
            name="District Consumer Commission (DCDRC)",
            wait_days=21,
            action="auto_escalate",
            next_action="state_commission"
        ),
        EscalationLevel(
            level=2,
            name="State Consumer Commission (SCDRC)",
            wait_days=30,
            action="file_appeal",
            document_type="state_commission_appeal"
        ),
        EscalationLevel(
            level=3,
            name="National Consumer Commission (NCDRC)",
            wait_days=45,
            action="file_appeal",
            document_type="national_commission_appeal"
        ),
        EscalationLevel(
            level=4,
            name="RTI to Ministry of Consumer Affairs",
            wait_days=30,
            action="file_rti",
            purpose="pressure_escalation"
        )
    ],
    "EPFO": [
        EscalationLevel(
            level=1, name="EPFO Grievance Portal",
            wait_days=30, action="file_rti", next_action="rti_to_epfo"
        ),
        EscalationLevel(
            level=2, name="RTI to Regional PF Commissioner",
            wait_days=30, action="file_complaint", next_action="pf_commissioner_complaint"
        ),
        EscalationLevel(
            level=3, name="Central PF Commissioner",
            wait_days=21, action="legal_notice", next_action="labour_court"
        )
    ],
    "RTI": [
        EscalationLevel(
            level=1, name="First Information Officer (PIO)",
            wait_days=30, action="file_appeal", next_action="first_appeal"
        ),
        EscalationLevel(
            level=2, name="First Appellate Authority (FAA)",
            wait_days=45, action="file_appeal", next_action="cic_complaint"
        ),
        EscalationLevel(
            level=3, name="Central Information Commission (CIC)",
            wait_days=90, action="writ_petition", next_action="high_court_writ"
        )
    ]
}
