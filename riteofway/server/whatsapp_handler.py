"""
RiteOfWay WhatsApp Interaction Layer.
Handles multi-lingual communication flows, document collection, and voice integration.
"""
from typing import Dict, Any, List
from loguru import logger
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

from riteofway.core.config import get_settings
from riteofway.cases.schemas import GrievanceCase

DOCUMENT_CHECKLIST_BY_TYPE = {
    "ecommerce_refund": [
        "Order confirmation (screenshot or PDF)",
        "Payment proof (bank statement or UPI screenshot)",
        "Delivery failure proof (screenshot of app showing non-delivery)",
        "Communication with company (emails/chat screenshots)"
    ],
    "epfo_pf": [
        "UAN card or PF passbook",
        "Salary slips showing PF deduction (last 3 months)",
        "Employment letter or ID card",
        "Bank account details"
    ],
    "rti_general": [
        "Aadhaar or Government ID Proof",
        "Below Poverty Line (BPL) Card (If claiming fee exemption)"
    ],
    "banking_dispute": [
        "Bank account statement",
        "Copy of complaint filed with bank",
        "Transaction ID/SMS proof of disputed transaction"
    ]
}

class WhatsAppHandler:
    def __init__(self):
        self.settings = get_settings()
        self.llm = ChatAnthropic(
            model="claude-3-haiku-20240307",
            api_key=self.settings.anthropic_api_key,
            temperature=0.3
        )

    async def _generate_localized_message(self, english_message: str, target_language: str) -> str:
        """
        Translates and culturally adapts the system message to the user's preferred language.
        Handles Hindi, Marathi, Bhojpuri, and English.
        """
        if target_language.lower() == "en":
            return english_message
            
        logger.debug(f"Translating message to {target_language}")
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are RiteOfWay, a highly competent, reassuring legal execution agent.
Translate the following English message into {target_language}.
Maintain a calm, professional, and confident tone.
If Bhojpuri, use simple, direct rural phrasing.
Do not add any additional commentary, just output the translated text."""),
            ("human", "{text}")
        ])
        
        response = await self.llm.ainvoke({"text": english_message})
        return response.content.strip()

    async def send_intake_clarification(self, user_id: str, case: GrievanceCase, questions: List[str]):
        """Flow 1: Grievance Intake Clarification"""
        q_str = "\n".join([f"{i+1}. {q}" for i, q in enumerate(questions)])
        msg = (
            f"Got it. This sounds like a {case.grievance_type} complaint against {case.opposite_party.name}.\n"
            f"A few quick questions:\n{q_str}"
        )
        localized = await self._generate_localized_message(msg, case.user_language)
        self._dispatch_whatsapp(user_id, localized)

    async def send_document_request(self, user_id: str, case: GrievanceCase, doc_type: str):
        """Flow 2: Document Collection"""
        checklist = DOCUMENT_CHECKLIST_BY_TYPE.get(doc_type, ["Relevant ID proof", "Supporting evidence"])
        docs_str = "\n".join([f"- {d}" for d in checklist])
        
        msg = (
            f"I'll help you file a complaint with the {case.forum_decision.primary_forum}.\n"
            f"I need a few documents from you:\n{docs_str}\n\n"
            f"Send them as photos or PDFs."
        )
        localized = await self._generate_localized_message(msg, case.user_language)
        self._dispatch_whatsapp(user_id, localized)

    async def send_status_update(self, user_id: str, case: GrievanceCase, days_elapsed: int, next_action_date: str):
        """Flow 3: Weekly proactive status update"""
        msg = (
            f"RiteOfWay Update — {case.opposite_party.name}:\n"
            f"- Status: Awaiting response from {case.forum_decision.primary_forum}\n"
            f"- Filed on: {case.created_at.date()} | {days_elapsed} days ago\n"
            f"- Next action: If no response by {next_action_date}, I'll escalate automatically.\n"
            f"- No action needed from you."
        )
        localized = await self._generate_localized_message(msg, case.user_language)
        self._dispatch_whatsapp(user_id, localized)

    async def send_escalation_notification(self, user_id: str, case: GrievanceCase, old_forum: str, new_forum: str, ref_num: str):
        """Flow 4: Escalation Notification"""
        msg = (
            f"Action Update: Your complaint against {case.opposite_party.name} has been escalated.\n"
            f"- Previous forum: {old_forum} (no response within statutory period)\n"
            f"- New filing: {new_forum}, Reference: {ref_num}\n"
            f"I'll continue monitoring and update you."
        )
        localized = await self._generate_localized_message(msg, case.user_language)
        self._dispatch_whatsapp(user_id, localized)

    async def send_resolution_celebration(self, user_id: str, case: GrievanceCase, outcome: str):
        """Flow 5: Resolution Celebration"""
        msg = (
            f"Great news! Your complaint against {case.opposite_party.name} has been resolved!\n"
            f"- Outcome: {outcome}\n"
            f"Is there anything else I can help you with?"
        )
        localized = await self._generate_localized_message(msg, case.user_language)
        self._dispatch_whatsapp(user_id, localized)

    async def process_voice_interaction(self, user_id: str, voice_text: str, target_language: str):
        """Flow 6: Voice Interaction (via VaakShastra)"""
        logger.info(f"Processing Voice Input from VaakShastra: '{voice_text}'")
        # In actual implementation, this feeds into the LangGraph intake
        # and the response is sent back as synthesized audio via VaakShastra API
        response_text = "I have registered your grievance. Please upload the documents."
        localized = await self._generate_localized_message(response_text, target_language)
        
        # MOCK: Send to VaakShastra for TTS
        logger.info(f"Sending to VaakShastra for TTS ({target_language}): {localized}")

    def _dispatch_whatsapp(self, user_id: str, message: str):
        """Mocks the Twilio/Meta WhatsApp API call."""
        logger.info(f"[WhatsApp -> {user_id}]:\n{message}\n")
