"""
RiteOfWay Escalation Timer Engine.
The persistence mechanism that ensures ignored complaints are escalated automatically.
"""
from datetime import datetime, timedelta
from loguru import logger

from riteofway.escalation.hierarchies import ESCALATION_HIERARCHIES, EscalationLevel
from riteofway.escalation.drafter import EscalationDocumentDrafter
from riteofway.automation.portals.edaakhil_portal import EDaakhilPortal

class EscalationTimerEngine:
    def __init__(self):
        self.drafter = EscalationDocumentDrafter()
        
    async def register_escalation_timer(self, case_id: str, current_level: int, filing_date: datetime, forum_type: str) -> str:
        """
        Registers the next escalation timer in the database.
        """
        hierarchy = ESCALATION_HIERARCHIES.get(forum_type, [])
        if current_level >= len(hierarchy):
            logger.info(f"Case {case_id} has reached maximum escalation tier.")
            return None
            
        next_level_config: EscalationLevel = hierarchy[current_level]
        target_date = filing_date + timedelta(days=next_level_config.wait_days)
        
        logger.info(f"Registered Escalation Timer for {case_id}: Tier {current_level+1} on {target_date.date()}")
        # DB Insert logic here
        return f"timer_{case_id}_{current_level+1}"

    async def check_case_resolution(self, case_id: str) -> bool:
        """
        Logs into the portal to check if the case is resolved before escalating.
        """
        logger.info(f"Checking resolution status for {case_id} before escalating...")
        # Mock Playwright check
        return False # Not resolved, proceed with escalation

    async def trigger_escalation(self, case_id: str, from_level: int, to_level: int):
        """
        Executes the escalation: drafts new document, files it, notifies user.
        """
        logger.warning(f"!!! TRIGGERING ESCALATION for case {case_id} to Level {to_level} !!!")
        
        # 1. Check if resolved
        is_resolved = await self.check_case_resolution(case_id)
        if is_resolved:
            logger.info(f"Case {case_id} is already resolved. Cancelling escalation.")
            return
            
        # 2. Draft escalation document
        hierarchy = ESCALATION_HIERARCHIES.get("CONSUMER", [])
        next_level = hierarchy[to_level - 1]
        
        # mock prior filing
        prior_filings = [{"portal_reference_id": "CC/123/2026", "filed_at": "2026-05-01"}]
        doc_html = await self.drafter.draft_escalation_letter({"case_id": case_id}, next_level, prior_filings)
        
        # 3. File automatically (mock)
        logger.info("Executing Playwright automated appeal filing...")
        
        # 4. Notify User
        whatsapp_msg = (
            f"RiteOfWay Update: Your complaint against the Opposite Party has not been resolved "
            f"in {next_level.wait_days} days. I've filed an escalation with {next_level.name} on your behalf. "
            f"You don't need to do anything. I'll keep you updated."
        )
        logger.info(f"Sent WhatsApp: {whatsapp_msg}")
        
        # 5. Register next timer
        await self.register_escalation_timer(case_id, to_level, datetime.utcnow(), "CONSUMER")
