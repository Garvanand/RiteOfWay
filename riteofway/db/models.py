"""
RiteOfWay SQLAlchemy Database Models.
"""
from sqlalchemy import Column, String, DateTime, JSON, Boolean, Integer, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

Base = declarative_base()

class LegalCase(Base):
    __tablename__ = "cases"

    case_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=False, index=True)
    forum = Column(String, nullable=False) # CONSUMER, EPFO, RTI
    status = Column(String, nullable=False, default="INTAKE") 
    respondent_name = Column(String)
    facts = Column(JSON, default=dict)
    filed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    filings = relationship("Filing", back_populates="case", cascade="all, delete-orphan")
    escalations = relationship("EscalationTimer", back_populates="case", cascade="all, delete-orphan")

class Filing(Base):
    __tablename__ = "filings"

    filing_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    case_id = Column(String, ForeignKey("cases.case_id"), nullable=False)
    portal_reference_id = Column(String) # Application No. / Grievance Reg No.
    document_pdf_path = Column(String)
    filing_tier = Column(Integer, default=1) # 1=Initial, 2=First Appeal, etc.
    filed_at = Column(DateTime, default=datetime.utcnow)

    case = relationship("LegalCase", back_populates="filings")

class EscalationTimer(Base):
    __tablename__ = "escalations"

    escalation_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    case_id = Column(String, ForeignKey("cases.case_id"), nullable=False)
    next_escalation_date = Column(DateTime, nullable=False, index=True) # Used by Celery Beat
    escalation_type = Column(String, nullable=False) # 'STATE_COMMISSION', 'RTI_FORCE'
    is_executed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    case = relationship("LegalCase", back_populates="escalations")
