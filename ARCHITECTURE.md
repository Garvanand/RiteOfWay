# RiteOfWay Architecture

RiteOfWay serves as the legal backbone of the AgentOS ecosystem, providing "execution-as-a-service" for complex bureaucratic processes in India.

## High-Level Architecture

The system is broken down into five major modules running asynchronously.

```mermaid
graph TD
    A[GhostCFO / MeshMed] -->|POST /submit| B(AgentOS API Layer)
    C[User WhatsApp] -->|Webhook| B
    
    B --> D{LangGraph Intake Pipeline}
    D -->|Classify| E[Forum Router]
    D -->|Checklist| F[WhatsApp Handler]
    
    E --> G[Document Drafter]
    G --> H[ReportLab PDF Generator]
    
    H --> I[Case Repository PostgreSQL]
    
    J[Celery Beat Scheduler] -->|Every 6 Hours| K{Escalation Engine}
    K -->|Query Pending| I
    K -->|Escalation Needed| L[Playwright Automation Layer]
    
    L --> M[Government Portals]
    L --> N[Claude Vision CAPTCHA Solver]
```

## Module Breakdown

### 1. `riteofway/classification/`
Contains the `ForumRouter`. This is the intelligence layer using `claude-3-opus`. It relies on a heavy pre-classification regex map for instantaneous routing (e.g., `epfo` keywords) and falls back to deep reasoning for complex boundaries (e.g., distinguishing between RERA and Consumer Court).

### 2. `riteofway/cases/`
The Persistence Layer. 
- **PostgreSQL**: Implements deep JSON schemas (`GrievanceCase`, `FilingRecord`, `EscalationTimer`).
- **Partitioning**: The `status_checks` table is partitioned by year to ensure continuous background polling by Celery remains highly performant over long timelines.

### 3. `riteofway/drafting/`
The Document Synthesis Layer.
- **Prompts**: Deeply constrained LLM prompts generating highly specific legal templates (e.g., Consumer Protection Act Section 35 complaints).
- **PDF Generation**: `ReportLab` guarantees that exact legal formatting (Times New Roman, 1.5 spacing, 2.5cm margins) is respected, and permanently affixes the `LEGAL_DISCLAIMER` to all AI-generated outputs.

### 4. `riteofway/automation/`
The Playwright Execution Layer.
- Manages isolated Chromium contexts equipped with stealth properties to survive 10-minute session timeouts and brute-force resets on government portals.
- Integrates a `CAPTCHAHandler` utilizing Claude Vision to solve visual noise logic gates automatically.

### 5. `riteofway/escalation/`
The Bureaucratic Pressure Engine.
- Powered by `Celery Beat`. It queries PostgreSQL every 6 hours for pending `EscalationTimer` deadlines. 
- If a portal fails to respond within the statutory limit (e.g., 21 days), it automatically triggers the `Playwright` engine to file an appeal to the next administrative level.

### 6. `riteofway/server/`
The User Interaction Layer.
- Contains the `WhatsAppHandler`. Instead of static text templates, it passes English logic templates through `claude-3-haiku` to culturally adapt phrasing to Hindi, Marathi, or Bhojpuri in real-time, feeding seamlessly into the VaakShastra voice pipeline.
