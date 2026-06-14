"""
RiteOfWay Escalation Drafter.
Generates escalation letters linking chronologically back to prior ignored complaints.
"""
from loguru import logger
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from riteofway.core.config import get_settings
from riteofway.escalation.hierarchies import EscalationLevel

class EscalationDocumentDrafter:
    def __init__(self):
        self.settings = get_settings()
        self.llm = ChatAnthropic(
            model="claude-3-opus-20240229",
            api_key=self.settings.anthropic_api_key,
            temperature=0.0
        )

    async def draft_escalation_letter(self, original_case: dict, escalation_level: EscalationLevel, prior_filings: list) -> str:
        """
        Drafts the escalation document maintaining an ironclad paper trail.
        """
        logger.info(f"Drafting {escalation_level.name} escalation for case {original_case.get('case_id')}")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an Indian appellate legal drafter.
Draft a formal escalation letter. You MUST include:
1. Reference to the original filing (number + date).
2. All prior escalations in chronological order.
3. The exact number of days elapsed without response.
4. The relief sought.

Maintain a purely factual, legal tone. Do not use inflammatory language. The goal is to create an undeniable bureaucratic paper trail.
"""),
            ("human", "Prior Filings:\n{prior_filings}\n\nEscalation Target:\n{escalation_target}\n\nDraft the escalation.")
        ])
        
        # MOCK IMPLEMENTATION
        mock_escalation = f"""
        <p><b>REF: Failure to respond to Grievance No. {prior_filings[0].get('portal_reference_id', 'X')}</b></p>
        <p>1. That the original grievance was filed on {prior_filings[0].get('filed_at', 'Y')}.</p>
        <p>2. That {escalation_level.wait_days} days have elapsed without any statutory response or resolution, which constitutes a severe deficiency in service.</p>
        <p>3. This escalation is filed before the {escalation_level.name} seeking immediate intervention.</p>
        """
        
        return mock_escalation
