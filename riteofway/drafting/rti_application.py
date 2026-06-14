"""
RTI Application Drafter.
Generates Right to Information Act 2005 applications, heavily utilized 
as a bureaucratic pressure escalation tool.
"""
from typing import Dict, Any
from loguru import logger
from pydantic import BaseModel
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from riteofway.core.config import get_settings

class RTIDraftResponse(BaseModel):
    questions_html: str
    pio_address: str

class RTIDrafter:
    def __init__(self):
        self.settings = get_settings()
        self.llm = ChatAnthropic(
            model="claude-3-opus-20240229",
            api_key=self.settings.anthropic_api_key,
            temperature=0.0
        )

    async def draft_pressure_rti(self, stuck_case: Dict[str, Any]) -> RTIDraftResponse:
        """
        Drafts an RTI specifically designed to unblock a stuck grievance 
        (e.g., an EPFO complaint ignored for 30 days).
        """
        logger.info(f"Drafting Pressure RTI for stuck case: {stuck_case.get('case_id')}")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are drafting an RTI Application under the RTI Act 2005.
This RTI is being used as a PRESSURE TOOL to unblock a stuck complaint in a government department.

The information sought must force accountability:
1. "Please provide the certified copy of the daily progress report made on my complaint number [X]."
2. "Please provide the names and designations of the officials with whom my complaint has been lying during this period."
3. "Please inform the action taken against the official for failing to resolve the complaint within the citizen charter timeline."

Keep questions numbered and purely factual. Do not ask "Why" (which is not covered under RTI), ask for "Records indicating reasons".
"""),
            ("human", "Stuck Case Details:\n{details}\n\nDraft the RTI Questions.")
        ])
        
        mock_questions = f"""
        <ol>
            <li>Please provide the certified copy of the daily progress report for Grievance Number {stuck_case.get('reference_id', 'X')} filed on {stuck_case.get('filed_date', 'Y')}.</li>
            <li>Please provide the names and designations of the officials responsible for processing this grievance.</li>
            <li>Please provide a copy of the rules or citizen charter specifying the maximum time limit to resolve such grievances.</li>
        </ol>
        """
        
        return RTIDraftResponse(
            questions_html=mock_questions,
            pio_address="Public Information Officer, Regional EPFO Office, [City]"
        )
