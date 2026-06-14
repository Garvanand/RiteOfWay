"""
RiteOfWay Celery Tasks.
"""
from loguru import logger
import asyncio
from celery import shared_task
from riteofway.escalation.engine import EscalationTimerEngine

engine = EscalationTimerEngine()

@shared_task(name="riteofway.worker.tasks.check_and_trigger_escalations")
def check_and_trigger_escalations():
    """
    Celery Beat task running every 6 hours to query Postgres for due escalations.
    """
    logger.info("Celery Beat: Running Escalation Engine Check...")
    
    # Mock DB hit
    due_escalations = [
        {"case_id": "case_999", "from_level": 1, "to_level": 2}
    ]
    
    if not due_escalations:
        logger.info("No escalations due.")
        return
        
    loop = asyncio.get_event_loop()
    for task in due_escalations:
        loop.run_until_complete(
            engine.trigger_escalation(
                task["case_id"], 
                task["from_level"], 
                task["to_level"]
            )
        )
