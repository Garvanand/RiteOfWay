-- RiteOfWay PostgreSQL Schema Definition

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE riteofway.cases (
    case_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) NOT NULL,
    grievance_type VARCHAR(100),
    forum_decision JSONB,
    claim_amount DECIMAL(15, 2),
    grievance_description TEXT,
    structured_facts JSONB,
    total_days_active INT DEFAULT 0,
    current_escalation_level INT DEFAULT 0,
    user_language VARCHAR(10) DEFAULT 'en'
);

CREATE INDEX idx_cases_user_id ON riteofway.cases(user_id);
CREATE INDEX idx_cases_status ON riteofway.cases(status);

CREATE TABLE riteofway.opposite_parties (
    party_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID REFERENCES riteofway.cases(case_id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    address TEXT,
    email VARCHAR(255),
    phone VARCHAR(50),
    gstin VARCHAR(50)
);

CREATE TABLE riteofway.case_documents (
    document_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID REFERENCES riteofway.cases(case_id) ON DELETE CASCADE,
    document_type VARCHAR(100),
    file_path TEXT NOT NULL,
    uploaded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE riteofway.generated_documents (
    document_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID REFERENCES riteofway.cases(case_id) ON DELETE CASCADE,
    document_type VARCHAR(100),
    file_path TEXT NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_filed BOOLEAN DEFAULT FALSE
);

CREATE TABLE riteofway.filing_records (
    filing_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID REFERENCES riteofway.cases(case_id) ON DELETE CASCADE,
    filed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    forum VARCHAR(100),
    portal VARCHAR(100),
    filing_method VARCHAR(50),
    case_number VARCHAR(100),
    confirmation_screenshot TEXT,
    filing_fee_paid DECIMAL(10, 2),
    next_escalation_date DATE,
    status VARCHAR(50)
);

CREATE TABLE riteofway.escalation_timers (
    timer_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID REFERENCES riteofway.cases(case_id) ON DELETE CASCADE,
    escalation_level INT NOT NULL,
    trigger_date DATE NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    triggered_at TIMESTAMP WITH TIME ZONE,
    result TEXT
);

CREATE INDEX idx_escalation_timers_trigger_date ON riteofway.escalation_timers(trigger_date) WHERE status = 'pending';

CREATE TABLE riteofway.case_communications (
    comm_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID REFERENCES riteofway.cases(case_id) ON DELETE CASCADE,
    channel VARCHAR(50) DEFAULT 'whatsapp',
    direction VARCHAR(20), -- 'inbound', 'outbound'
    message_content TEXT,
    sent_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Partitioned Status Checks Table by Year
CREATE TABLE riteofway.status_checks (
    check_id UUID DEFAULT uuid_generate_v4(),
    case_id UUID REFERENCES riteofway.cases(case_id) ON DELETE CASCADE,
    checked_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    portal_status TEXT,
    internal_status VARCHAR(50),
    PRIMARY KEY (check_id, checked_at)
) PARTITION BY RANGE (checked_at);

CREATE TABLE riteofway.status_checks_2026 PARTITION OF riteofway.status_checks
    FOR VALUES FROM ('2026-01-01') TO ('2027-01-01');

CREATE TABLE riteofway.status_checks_2027 PARTITION OF riteofway.status_checks
    FOR VALUES FROM ('2027-01-01') TO ('2028-01-01');

CREATE INDEX idx_status_checks_case_id ON riteofway.status_checks(case_id);
