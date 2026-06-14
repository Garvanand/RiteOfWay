"""
RiteOfWay Legal Notice System.
Generates mandatory pre-filing legal notices under the Consumer Protection Act.
"""
from typing import Dict, Any, Literal, List, Optional
from pydantic import BaseModel
from loguru import logger
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from datetime import datetime

from riteofway.core.config import get_settings

# ==========================================
# SCHEMAS
# ==========================================

class CompanyContacts(BaseModel):
    company_name: str
    grievance_email: Optional[str]
    ceo_email: Optional[str]
    registered_address: Optional[str]
    phone_number: Optional[str]

class LegalNoticeResponse(BaseModel):
    notice_body_html: str
    delivery_instructions: str

class NoticeDeliveryStatus(BaseModel):
    sent_at: datetime
    delivery_confirmed: bool = False
    response_received: bool = False
    response_adequate: bool = False
    method: Literal["email", "whatsapp", "registered_post"]

class LegalNoticeTracker(BaseModel):
    case_id: str
    notice_id: str
    recipient: CompanyContacts
    delivery_status: List[NoticeDeliveryStatus]
    expires_at: datetime  # 15 days from delivery_confirmed

# ==========================================
# COMPANY CONTACT FINDER
# ==========================================

class CompanyContactFinder:
    async def find_company_contacts(
        self,
        company_name: str,
        company_type: Literal["ecommerce", "bank", "insurance", "telecom", "builder", "other"]
    ) -> CompanyContacts:
        """
        Retrieves known grievance officers for major Indian companies.
        Falls back to generic/scraped templates for unknown companies.
        """
        logger.info(f"Looking up grievance contacts for: {company_name} ({company_type})")
        
        # Mocking top Indian companies for MVP
        KNOWN_CONTACTS = {
            "amazon": CompanyContacts(
                company_name="Amazon India",
                grievance_email="grievance.officer@amazon.in",
                ceo_email="amit.agarwal@amazon.in",
                registered_address="Brigade Gateway, 8th Floor, 26/1, Dr. Rajkumar Road, Malleshwaram West, Bangalore 560055"
            ),
            "flipkart": CompanyContacts(
                company_name="Flipkart Internet Pvt Ltd",
                grievance_email="grievance.officer@flipkart.com",
                ceo_email="kalyan.k@flipkart.com",
                registered_address="Buildings Alyssa, Begonia & Clove Embassy Tech Village, Outer Ring Road, Devarabeesanahalli Village, Bengaluru 560103"
            ),
            "hdfc": CompanyContacts(
                company_name="HDFC Bank Ltd",
                grievance_email="grievance.redressal@hdfcbank.com",
                ceo_email="sashidhar.jagdishan@hdfcbank.com",
                registered_address="HDFC Bank House, Senapati Bapat Marg, Lower Parel, Mumbai 400013"
            ),
            "airtel": CompanyContacts(
                company_name="Bharti Airtel Ltd",
                grievance_email="appellate.authority@airtelmail.in",
                ceo_email="gopal.vittal@airtel.com",
                registered_address="Bharti Crescent, 1, Nelson Mandela Road, Vasant Kunj, Phase II, New Delhi 110070"
            )
        }
        
        normalized_name = company_name.lower().strip()
        for key, contacts in KNOWN_CONTACTS.items():
            if key in normalized_name:
                return contacts
                
        # Unknown fallback
        return CompanyContacts(
            company_name=company_name,
            grievance_email=f"grievance@{company_name.lower().replace(' ', '')}.com",
            registered_address="[REQUIRED: Insert Registered Address via MCA21 Search]"
        )

# ==========================================
# LEGAL NOTICE DRAFTER
# ==========================================

class LegalNoticeDrafter:
    def __init__(self):
        self.settings = get_settings()
        self.llm = ChatAnthropic(
            model="claude-3-opus-20240229",
            api_key=self.settings.anthropic_api_key,
            temperature=0.0
        )

    async def draft_notice(self, case_facts: dict, opp_party: CompanyContacts) -> LegalNoticeResponse:
        logger.info(f"Drafting legal notice to {opp_party.company_name}")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a senior Indian advocate drafting a mandatory pre-filing Legal Notice.
This notice is issued under the Consumer Protection Act, 2019.

STRICT LEGAL CONSTRAINTS:
1. Tone must be highly formal, stern, and legally precise ("We hereby call upon you...", "You are hereby notified...").
2. Calculate and explicitly state the specific relief amounts: principal amount + interest calculated at 12% p.a. from cause of action date + compensation for mental agony.
3. The response timeframe MUST explicitly state: "within 15 days of receipt of this notice".
4. MUST include the clause: "TIME IS OF THE ESSENCE".
5. MUST include the clause: "This notice is WITHOUT PREJUDICE to our other legal rights and remedies."
6. The consequence of non-compliance MUST be stated as: "failing which we shall be constrained to initiate appropriate legal proceedings before the competent consumer forum, at your sole risk as to costs and consequences."
7. DO NOT fabricate facts. DO NOT threaten criminal action (like FIRs or arrest) for civil disputes.
8. Output the result in HTML format suitable for PDF generation.
"""),
            ("human", "Case Facts:\n{facts}\nOpposite Party:\n{opp_party}\n\nDraft the Legal Notice.")
        ])
        
        # MOCK IMPLEMENTATION
        mock_html = f"""
        <p><b>SUBJECT: LEGAL NOTICE UNDER THE CONSUMER PROTECTION ACT, 2019</b></p>
        <p>Sir/Madam,</p>
        <p>Under instructions from and on behalf of my client, {case_facts.get('complainant_name', '[Client Name]')}, I hereby serve upon you the following legal notice:</p>
        <p>1. That my client purchased goods/services from your company on {case_facts.get('date', '[Date]')}.</p>
        <p>2. That your failure to provide the promised service constitutes a gross deficiency in service and unfair trade practice under the Consumer Protection Act, 2019.</p>
        <p>3. You are hereby called upon to refund the principal amount of ₹{case_facts.get('amount', 'X')}, along with interest at the rate of 12% per annum from the date of default, plus ₹10,000 towards mental agony and litigation costs.</p>
        <p><b>TIME IS OF THE ESSENCE.</b></p>
        <p>You are hereby called upon to comply with this demand within 15 days of receipt of this notice, failing which we shall be constrained to initiate appropriate legal proceedings before the competent consumer forum, at your sole risk as to costs and consequences.</p>
        <p><b>This notice is WITHOUT PREJUDICE to our other legal rights and remedies.</b></p>
        """
        
        delivery_instructions = (
            "1. Primary: Email PDF to grievance officer.\n"
            "2. Secondary: Send WhatsApp to OP customer care number with screenshot.\n"
            "3. Tertiary: Send via Registered Post Acknowledgment Due (RPAD)."
        )
        
        return LegalNoticeResponse(
            notice_body_html=mock_html,
            delivery_instructions=delivery_instructions
        )
