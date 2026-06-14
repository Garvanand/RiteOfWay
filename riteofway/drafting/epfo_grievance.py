"""
EPFO Grievance Drafter.
Generates highly structured grievance payloads for epfigms.gov.in.
"""
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from loguru import logger
from riteofway.core.config import get_settings

class EPFOGrievanceType(str, Enum):
    PF_WITHDRAWAL_DELAY = "PF_WITHDRAWAL_DELAY"
    UAN_KYC_ISSUE = "UAN_KYC_ISSUE"
    PENSION_SETTLEMENT = "PENSION_SETTLEMENT"
    PASSBOOK_ISSUE = "PASSBOOK_ISSUE"

class EPFOGrievanceData(BaseModel):
    uan: str
    member_id: Optional[str]
    establishment_code: str
    grievance_type: EPFOGrievanceType
    grievance_description: str  # max 2000 chars
    supporting_documents: List[str]

class EPFOGrievanceDrafter:
    def __init__(self):
        self.settings = get_settings()
        self.llm = ChatAnthropic(
            model="claude-3-opus-20240229",
            api_key=self.settings.anthropic_api_key,
            temperature=0.0
        )

    async def draft(self, narrative: str, context: dict) -> EPFOGrievanceData:
        logger.info("Drafting EPFO Grievance payload.")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an Indian Labor Law expert drafting a grievance for the EPFO EPFiGMS portal.
            
You must draft a precise, factual grievance description in <= 1800 characters.
Structure the description:
1. WHAT was due (e.g., Form 19/10C settlement)
2. WHAT was not done (e.g., Claim rejected, No action taken)
3. SINCE WHEN (Timeline of events)
4. FINANCIAL IMPACT
5. RESOLUTION SOUGHT

Do NOT exceed 1800 characters. Be extremely professional and concise.
"""),
            ("human", "Narrative:\n{narrative}\n\nDraft the description.")
        ])
        
        # MOCK IMPLEMENTATION FOR MVP
        mock_desc = (
            "1. WHAT WAS DUE: Settlement of PF Form 19.\n"
            "2. WHAT WAS NOT DONE: Claim ID 1234 was submitted but remains stuck in 'Under Process' status.\n"
            "3. SINCE WHEN: Submitted 45 days ago.\n"
            "4. RESOLUTION SOUGHT: Immediate settlement and crediting of PF amount to registered bank account."
        )
        
        return EPFOGrievanceData(
            uan=context.get("uan", "[REQUIRED: UAN]"),
            member_id=context.get("member_id", ""),
            establishment_code=context.get("establishment_code", ""),
            grievance_type=EPFOGrievanceType.PF_WITHDRAWAL_DELAY,
            grievance_description=mock_desc,
            supporting_documents=["claim_receipt.pdf"]
        )
