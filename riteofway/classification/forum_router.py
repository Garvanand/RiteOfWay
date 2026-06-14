"""
RiteOfWay Grievance Classification and Forum Routing System.
"""
import re
import json
from loguru import logger
from typing import Optional, Dict, Any
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from riteofway.core.config import get_settings
from riteofway.api.schemas import ForumDecision

# ==============================================================================
# RULE-BASED PRE-CLASSIFICATION
# ==============================================================================

QUICK_CLASSIFY_RULES = {
    r"\b(epfo|pf|provident fund|uan|pension fund)\b": "labor_epfo",
    r"\b(rera|builder|flat|apartment|possession delay|real estate)\b": "real_estate_rera",
    r"\b(rti|right to information|public information|pio)\b": "rti",
    r"\b(insurance|claim reject|mediclaim|health insurance|life insurance)\b": "insurance",
    r"\b(rbi|bank|savings account|fd|loan noc|credit card fraud)\b": "banking",
    r"\b(amazon|flipkart|refund|defective product|ecommerce|e-commerce)\b": "consumer_ecommerce",
    r"\b(wages|salary not paid|wrongful termination|labor court)\b": "labor_wages"
}

# ==============================================================================
# CLAUDE SYSTEM PROMPT
# ==============================================================================

FORUM_CLASSIFICATION_SYSTEM_PROMPT = """
You are the Chief Legal Architect for RiteOfWay, an Indian legal execution engine.
Your job is to analyze a citizen's grievance and map it to the EXACT legally correct forum in India.
Filing in the wrong forum results in automatic dismissal. You must be legally rigorous.

### HIERARCHY & RULES:

1. CONSUMER GRIEVANCES (Consumer Protection Act 2019):
   - Claim < ₹1 crore: District Consumer Disputes Redressal Commission (DCDRC). Portal: edaakhil.nic.in
   - ₹1cr - ₹10cr: State Commission (SCDRC).
   - > ₹10cr: National Commission (NCDRC).
   - Note: Includes medical negligence, e-commerce, airlines.
   - Limitation: 2 years from cause of action.
   - Mandatory Pre-filing: Legal notice to opposite party (15 days).

2. REAL ESTATE (RERA):
   - CRITICAL RULE: NEVER route builder/real estate delays to Consumer Court. They MUST go to State RERA. The Supreme Court allows parallel remedies, but practically RERA is the specific statutory forum.

3. BANKING GRIEVANCES:
   - Must FIRST go to Bank's internal grievance cell (Wait 30 days).
   - Then: RBI Banking Ombudsman (bankingombudsman.rbi.org.in).

4. INSURANCE GRIEVANCES:
   - Must FIRST go to Insurance internal cell (Wait 30 days).
   - Then: Insurance Ombudsman (IRDAI).

5. EPFO / PF:
   - Route to EPFiGMS (epfigms.gov.in).

6. RTI (Right to Information):
   - Any public authority. First to PIO, then FAA (30 days), then CIC/SIC (45 days).

### OUTPUT RULES:
- Output strictly in the requested JSON schema.
- Ask clarifying questions in `warning_flags` if details are missing.
- Flag time-bar issues prominently. If the cause of action is >2 years old for a consumer case, note that condonation of delay requires a strong affidavit.
"""

# ==============================================================================
# ROUTER LOGIC
# ==============================================================================

class ForumRouter:
    def __init__(self):
        self.settings = get_settings()
        self.llm = ChatAnthropic(
            model="claude-3-opus-20240229", # Opus for high reasoning accuracy
            api_key=self.settings.anthropic_api_key,
            temperature=0.0
        )
        self.parser = PydanticOutputParser(pydantic_object=ForumDecision)
        
    async def route_grievance(self, narrative: str) -> ForumDecision:
        """
        Analyzes a grievance narrative and outputs a structured ForumDecision.
        Uses Regex fast-path first, falls back to LLM if ambiguous.
        """
        logger.info(f"Classifying grievance: {narrative[:50]}...")
        
        # 1. Fast-Path Regex Check
        fast_match = self._run_quick_classification(narrative)
        if fast_match:
            logger.info(f"Regex Quick Match found: {fast_match}")
            # Even with a quick match, we run the LLM to get the structured 
            # escalation hierarchy and limitation status, but we inject the 
            # pre-classification to guide the LLM instantly.
            narrative = f"[PRE-CLASSIFIED CATEGORY: {fast_match}]\n" + narrative

        # 2. LLM Deep Reasoning
        prompt = ChatPromptTemplate.from_messages([
            ("system", FORUM_CLASSIFICATION_SYSTEM_PROMPT),
            ("human", "Grievance:\n{narrative}\n\n{format_instructions}")
        ])
        
        chain = prompt | self.llm | self.parser
        
        try:
            decision = await chain.ainvoke({
                "narrative": narrative,
                "format_instructions": self.parser.get_format_instructions()
            })
            
            logger.info(f"Successfully classified into: {decision.primary_forum}")
            return decision
            
        except Exception as e:
            logger.error(f"Failed to classify grievance: {e}")
            raise

    def _run_quick_classification(self, narrative: str) -> Optional[str]:
        """Runs the QUICK_CLASSIFY_RULES regex map against the text."""
        text = narrative.lower()
        for pattern, category in QUICK_CLASSIFY_RULES.items():
            if re.search(pattern, text):
                return category
        return None
