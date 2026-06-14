"""
RTI Online Portal Automation.
https://rtionline.gov.in
"""
from loguru import logger
from riteofway.automation.base_portal import GovernmentPortalClient

class RTIOnlinePortal(GovernmentPortalClient):
    def __init__(self, case_id: str):
        super().__init__("https://rtionline.gov.in", case_id)

    async def file_rti(self, application_text: str, is_bpl: bool = False) -> dict:
        """
        Automates filing an RTI application.
        """
        logger.info(f"Filing RTI Application on rtionline.gov.in for {self.case_id}")
        
        try:
            await self.page.goto(self.portal_url, timeout=60000)
            await self.take_checkpoint_screenshot("1_homepage")
            
            # MOCK IMPLEMENTATION:
            # 1. Registration with email/mobile
            # 2. Select Ministry/Public Authority
            # 3. Fill application text (paste from generated RTI document)
            # 4. Pay ₹10 fee (or select BPL exemption)
            # 5. Submit and capture registration number
            
            logger.info("Successfully completed mock filing sequence on RTI Online.")
            
            return {
                "registration_number": "RTI/MOF/2026/089",
                "filing_date": "2026-06-13",
                "confirmation_screenshot": f"{self.screenshot_dir}/success.png",
                "status": "FEE_RECEIVED"
            }
            
        except Exception as e:
            logger.error(f"RTI Online automation failed: {e}")
            await self.take_checkpoint_screenshot("error_state")
            raise

    async def check_status(self, registration_number: str) -> str:
        """Check status of a previously filed RTI."""
        return "FORWARDED_TO_CPIO"
