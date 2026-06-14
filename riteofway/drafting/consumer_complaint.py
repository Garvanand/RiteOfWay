"""
Consumer Court Complaint Drafter.
Generates compliant legal documents under the Consumer Protection Act 2019.
"""
from typing import Dict, Any, List
from loguru import logger
from pydantic import BaseModel
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

from riteofway.core.config import get_settings

class ConsumerDraftResponse(BaseModel):
    complaint_body_html: str
    affidavit_html: str

class ConsumerComplaintDrafter:
    def __init__(self):
        self.settings = get_settings()
        self.llm = ChatAnthropic(
            model="claude-3-opus-20240229", 
            api_key=self.settings.anthropic_api_key,
            temperature=0.0
        )

    async def draft(self, case_facts: Dict[str, Any]) -> ConsumerDraftResponse:
        logger.info(f"Drafting Consumer Complaint for case: {case_facts.get('case_id')}")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a senior Indian advocate practicing in Consumer Forums.
Your task is to draft a formal Consumer Complaint under Section 35 of the Consumer Protection Act 2019.
You must adhere STRICTLY to the legal format.

Mandatory formatting rules:
1. Write facts in chronological numbered paragraphs (1., 2., 3.).
2. Use passive/formal construction ("The Opposite Party failed to...").
3. Calculate exact compensation claimed + litigation cost + mental agony.
4. Territorial jurisdiction paragraph must cite Section 34(2) of the Act (for DCDRC).
5. Pecuniary jurisdiction must cite Section 34(1) of the Act (for DCDRC).
6. Prayer must be highly specific: "Pass an order directing OP to refund ₹X with interest at 12% p.a."
7. Refer to evidence precisely: "as evidenced in Exhibit A-1".
8. DO NOT FABRICATE FACTS. If Aadhaar/GSTIN is missing, write [REQUIRED: Insert Aadhaar/GSTIN].
9. Return the drafting formatted in raw HTML fragments to be injected into our Jinja2 templates.
"""),
            ("human", "Case Facts:\n{facts}\n\nDraft the Complaint Body and the Verification/Affidavit. Output strictly as JSON with 'complaint_body_html' and 'affidavit_html' keys.")
        ])
        
        # We use a mocked LLM call for the structural implementation, 
        # normally this invokes `chain.ainvoke({"facts": case_facts})`.
        
        mock_body = f"""
        <p>1. That the Complainant is a consumer as defined under Section 2(7) of the Consumer Protection Act, 2019.</p>
        <p>2. That on {case_facts.get('transaction_date', '[REQUIRED: Date]')}, the Complainant purchased goods worth ₹{case_facts.get('claim_amount', 'X')} from the Opposite Party.</p>
        <p>3. That the goods delivered were defective, constituting a deficiency in service and unfair trade practice.</p>
        <p><b>JURISDICTION:</b> The Opposite Party conducts business within the territorial limits of this Hon'ble Commission, conferring jurisdiction under Section 34(2)(a).</p>
        <p><b>PRAYER:</b> It is most respectfully prayed that this Hon'ble Commission may be pleased to direct the Opposite Party to refund ₹{case_facts.get('claim_amount', 'X')} with 12% interest.</p>
        """
        
        mock_affidavit = """
        <p>I, the above-named deponent, do hereby solemnly affirm and declare that the contents of paragraphs 1 to X are true and correct to my knowledge.</p>
        """
        
        return ConsumerDraftResponse(
            complaint_body_html=mock_body,
            affidavit_html=mock_affidavit
        )
