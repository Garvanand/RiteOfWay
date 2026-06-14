"""
Base Playwright Automation class for Government Portals.
Handles browser context, anti-bot stealth, and session management.
"""
import os
from typing import Optional, Callable
from loguru import logger
from playwright.async_api import async_playwright, Browser, BrowserContext, Page

from riteofway.automation.captcha import CAPTCHAHandler

class GovernmentPortalClient:
    def __init__(self, portal_url: str, case_id: str):
        self.portal_url = portal_url
        self.case_id = case_id
        self.screenshot_dir = f"/tmp/riteofway/{case_id}/screenshots"
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.captcha_handler = CAPTCHAHandler()
        
        os.makedirs(self.screenshot_dir, exist_ok=True)

    async def __aenter__(self):
        """Launch Playwright browser, configure for stealth and stability."""
        logger.info(f"Initializing Playwright for {self.portal_url}")
        self.playwright = await async_playwright().start()
        
        # Chromium with stealth flags to avoid basic bot detection
        self.browser = await self.playwright.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-web-security" # Necessary for some poorly configured gov portals
            ]
        )
        
        # Set realistic user agent, viewport, locale
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1366, "height": 768},
            locale="en-IN",
            timezone_id="Asia/Kolkata",
            accept_downloads=True
        )
        
        self.page = await self.context.new_page()
        # Add stealth script injection if `playwright-stealth` was fully configured here
        
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    async def take_checkpoint_screenshot(self, step_name: str):
        """Screenshot every major step for audit trail and failure debugging."""
        if not self.page:
            return
        path = os.path.join(self.screenshot_dir, f"{step_name}.png")
        await self.page.screenshot(path=path)
        logger.debug(f"Checkpoint saved: {path}")

    async def handle_session_expiry(self, retry_action: Callable):
        """Re-login and retry if session expires (Common on 10 min inactivity)."""
        logger.warning("Session expired. Attempting re-login and retry.")
        # Specific portal logic would override this
        pass

    async def compress_document(self, file_path: str, max_kb: int = 500) -> str:
        """Compress PDF if too large for portal upload (Ghostscript/PyPDF2)."""
        # Mock logic
        logger.info(f"Compressing {file_path} to under {max_kb}KB")
        return file_path
