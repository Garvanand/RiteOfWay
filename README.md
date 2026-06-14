# Day 06: RiteOfWay

RiteOfWay is the Legal Execution and Bureaucratic Pressure Engine for AgentOS. 

Instead of merely offering legal advice, RiteOfWay automatically acts on behalf of the user to enforce their rights in Indian forums. It natively understands the complex Indian legal hierarchy (Consumer Courts, RERA, EPFO, RTI) and actively drives complaints through Playwright-based government portal automation.

## Features

- **Automated Intake & Legal Routing**: Uses LangGraph and Claude-3-Opus to map plain-language grievances directly to the exact legally appropriate Indian forum, predicting limitation periods and filing fees.
- **Legal Document Synthesis**: Generates perfectly formatted Consumer Court Complaints, EPFO Grievances, and tactical RTI Applications using ReportLab PDFs. Every document forces a non-negotiable AI-assistance disclaimer.
- **Portal Automation Engine**: Uses Playwright stealth browsers combined with Claude Vision to bypass CAPTCHAs and automatically file cases on notoriously unreliable government portals (`edaakhil.nic.in`, `epfigms.gov.in`, `rtionline.gov.in`).
- **Bureaucratic Escalation Engine**: A relentless persistence mechanism powered by Celery Beat. If a forum ignores a complaint beyond statutory deadlines (e.g., 21 days), RiteOfWay automatically drafts an appeal referencing the ignored complaint, files it at the higher tier, and updates the user via WhatsApp.
- **WhatsApp Interactivity**: Communicates proactively with users using dynamically translated, culturally-adapted phrasing via Claude-3-Haiku (supporting Hindi, Marathi, Bhojpuri, and English).

## Prerequisites

- Docker and Docker Compose
- Python 3.10+
- Playwright system dependencies

## Setup

1. Configure your environment:
   ```bash
   cd Day06_RiteOfWay
   cp .env.example .env
   # Edit .env and insert your Anthropic and 2Captcha API keys
   ```

2. To run the full AgentOS stack including RiteOfWay:
   Make sure you are at the root `AI-agents` directory and run:
   ```bash
   docker-compose -f docker-compose.yml -f Day06_RiteOfWay/docker-compose.extension.yml up -d --build
   ```

## Development

If running locally without Docker for development:

```bash
pip install -r requirements.txt
playwright install chromium
uvicorn riteofway.api.routes:router --reload
```
