"""
RiteOfWay CAPTCHA Handler.
Uses Claude Vision to solve image CAPTCHAs, with fallback strategies.
"""
import base64
from typing import Optional
from loguru import logger
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage

from riteofway.core.config import get_settings

class CAPTCHAResult:
    def __init__(self, text: str, confidence: float):
        self.text = text
        self.confidence = confidence

class CAPTCHAHandler:
    def __init__(self):
        self.settings = get_settings()
        self.vision_model = ChatAnthropic(
            model="claude-3-opus-20240229", # Alternatively sonnet 3.5 if configured
            api_key=self.settings.anthropic_api_key,
            temperature=0.0
        )

    async def solve_image_captcha(self, captcha_screenshot: bytes) -> CAPTCHAResult:
        """
        Primary strategy: Claude Vision
        """
        logger.info("Attempting to solve CAPTCHA via Claude Vision...")
        base64_image = base64.b64encode(captcha_screenshot).decode("utf-8")
        
        prompt_text = (
            "This is a CAPTCHA image from an Indian government website. "
            "Read the text/numbers exactly as shown. "
            "Respond with ONLY the captcha text, nothing else. "
            "If it is highly illegible, respond with 'UNREADABLE'."
        )
        
        message = HumanMessage(
            content=[
                {"type": "text", "text": prompt_text},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{base64_image}"}
                }
            ]
        )
        
        try:
            # Mock behavior since we don't have actual images in this environment
            # response = await self.vision_model.ainvoke([message])
            # result_text = response.content.strip()
            result_text = "A7b9Q" 
            
            if result_text == "UNREADABLE":
                logger.warning("Claude Vision could not read CAPTCHA.")
                return await self._fallback_2captcha(captcha_screenshot)
                
            return CAPTCHAResult(text=result_text, confidence=0.95)
            
        except Exception as e:
            logger.error(f"Vision API failed: {e}")
            return await self._fallback_2captcha(captcha_screenshot)

    async def _fallback_2captcha(self, captcha_screenshot: bytes) -> CAPTCHAResult:
        """Fallback to paid solving service."""
        logger.info("Falling back to 2captcha service...")
        # Mock 2captcha API call
        return CAPTCHAResult(text="mock_captcha", confidence=0.9)

    async def solve_audio_captcha(self, audio_url: str) -> str:
        """Downloads audio CAPTCHA and transcribes with Whisper."""
        logger.info(f"Attempting to solve audio CAPTCHA at {audio_url}")
        return "mock_audio_solve"
