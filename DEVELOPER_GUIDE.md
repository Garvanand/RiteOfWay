# RiteOfWay Developer Guide

This guide is intended for developers maintaining or extending the RiteOfWay legal execution engine.

## Adding a New Government Portal

Indian government portals frequently change. If you need to add a new portal (e.g., the Motor Accident Claims Tribunal) or update an existing one that changed its UI, follow these steps:

1. **Create the Portal Class**:
   Create a new file in `riteofway/automation/portals/` inheriting from `GovernmentPortalClient`.

   ```python
   from riteofway.automation.base_portal import GovernmentPortalClient

   class MACTPortal(GovernmentPortalClient):
       def __init__(self, case_id: str):
           super().__init__("https://newportal.gov.in", case_id)

       async def file_claim(self, data: dict):
           await self.page.goto(self.portal_url)
           # Implement Playwright steps here
   ```

2. **Integrate CAPTCHA Handling**:
   Use `self.captcha_handler.solve_image_captcha()` when encountering CAPTCHAs. Always take checkpoint screenshots before and after CAPTCHA resolution for debugging.

3. **Update the Router**:
   If this portal represents a new legal forum, update `QUICK_CLASSIFY_RULES` and `FORUM_CLASSIFICATION_SYSTEM_PROMPT` in `riteofway/classification/forum_router.py`.

## Modifying the Escalation Engine

The `ESCALATION_HIERARCHIES` dictionary in `riteofway/escalation/hierarchies.py` dictates the rigid legal timelines for the Celery Beat engine.

- **To add a new escalation tier**, append an `EscalationLevel` object to the relevant list.
- **Wait Days**: Ensure `wait_days` strictly matches statutory requirements (e.g., 30 days for RTI First Appeal).

## Debugging Failed Automations

When a Playwright automation fails, it automatically dumps screenshots into `/tmp/riteofway/{case_id}/screenshots/`.

1. Review the `error_state.png` screenshot.
2. Check if a new OTP or CAPTCHA variant was introduced.
3. If the failure is a permanent site change, update the selectors in the respective `portals/` file.

## Testing Locally

Run the evaluation harness to ensure your changes haven't broken the rigid legal constraints:
```bash
python -m riteofway.eval.harness
```
