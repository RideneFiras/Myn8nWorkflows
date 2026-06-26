# Gunia Consulting — Automation Project
## Context Document for Claude Code

---

## What We Are Building

We are building the **automation layer** for Gunia Consulting, a senior-led recruiting and hiring-systems consultancy based in Switzerland. The founder is Timo Gunia (ex-Google). The goal is to automate 4 systems that eliminate manual work and keep data in sync across all tools.

This is a **demo build**. We are not aiming for perfection — we are aiming for working, documented systems that show what the full automation looks like. Keep things simple and functional over elaborate.

---

## The 4 Systems to Build

### System 1 — Application Intake → Ranked Shortlist (PRIORITY)
Every applicant arrives in Manatal (the ATS), gets scored by AI 1-5, and the result is written back to the candidate record. High scores trigger a Telegram ping to Timo. Low scores with hard disqualifiers trigger an auto-rejection email in the candidate's language.

**Flow:**
1. Candidate applies (via Webflow form, LinkedIn, or email to growth@guniaconsulting.com)
2. Manatal creates the candidate record
3. Manatal webhook fires → n8n receives it
4. n8n fetches the candidate's CV text + the job's stored requirement JSON
5. n8n calls the LLM (GitHub Models API, OpenAI-compatible) to score the CV
6. n8n writes the score + reasoning back to Manatal (candidate notes field)
7. Score 4-5 → Telegram ping to Timo with name, role, score, one-line summary
8. Score 1-2 + hard disqualifier → auto-rejection email in candidate's language
9. Score 2.5-3.5 → lands in Timo's review queue, no auto-action

**Job requirement extraction (runs ONCE per job posting, not per candidate):**
- When a job is created or edited in Manatal, a separate n8n workflow fires
- LLM extracts structured requirements from the job description
- Result is stored in a Notion database keyed by Manatal job ID
- When scoring a candidate, n8n fetches this stored JSON from Notion — no re-extraction

**Scoring dimensions (weighted):**

| Dimension | Weight |
|---|---|
| Skills & experience match | 30% |
| Language fit | 25% |
| Location & availability | 20% |
| Seniority alignment | 15% |
| Career stability | 10% |

**Score tiers:**
- 4.0-5.0 → SHORTLIST → Telegram ping
- 2.5-3.5 → REVIEW → Timo queue only
- 1.0-2.0 + hard disqualifier hit → REJECT → auto-email in candidate's language

**Safeguards:**
- Never auto-reject anyone scored 2.5 or above
- Auto-rejection only fires when score is low AND a hard disqualifier is explicitly triggered (e.g. no German for a German-required role, completely wrong field)

---

### System 2 — Manatal ↔ Trello Sync
Clients see the candidate pipeline live in Trello. Manatal is the source of truth. Trello is the client-facing display only. Direction is always Manatal → Trello.

**Triggers:**
- New job opens in Manatal → n8n creates a Trello board from template, tagged by language (DE/EN)
- Candidate added to a job in Manatal → Trello card created in the right list
- Candidate stage changes in Manatal → Trello card moves to matching list
- Timo writes notes in Manatal → notes sync to Trello card description
- Job closes in Manatal → Trello board archives to "Past Jobs" folder

---

### System 3 — Manatal ↔ Webflow Job Board
Every open job appears on guniaconsulting.com/jobs automatically. Apply button pushes applicants back into Manatal. Direction is always Manatal → Webflow.

**Triggers:**
- Job opens in Manatal → n8n creates CMS item in Webflow with: Title, Location, Client, Engagement type, Description, Apply URL (Manatal-hosted form link), Language tag, Status
- Job description edited in Manatal → Webflow CMS item updates
- Job closes in Manatal → Webflow item status set to Closed, drops off public board

---

### System 4 — BD Pipeline
Weekly automated scan that surfaces warm leads for Timo.

**Flow:**
1. Weekly trigger in n8n
2. Search for companies in Switzerland/DACH that recently raised funding (Crunchbase or Dealroom API, or web search via Tavily)
3. Check if company is hiring without an internal recruiter (LinkedIn signal or job board scan)
4. Check warmth: compare against a CSV/Notion list of Timo's LinkedIn connections (27k+ first-degree)
5. Push lead to Notion BD pipeline with: company name, signal (funding round), warmth (warm/cold), suggested next action
6. Sorted warm to cold
7. Timo writes the outreach manually — the machine never sends the message

---

## Tool Stack

| Tool | Role | Access method |
|---|---|---|
| **Manatal** | ATS — candidate database, source of truth | REST API (token) + Webhooks |
| **n8n Cloud** | Workflow orchestration | MCP + web UI via Playwright |
| **Notion** | Store job requirement JSONs + BD pipeline | API (integration token) |
| **Trello** | Client-facing kanban | REST API (key + token) |
| **Webflow** | Public job board | REST API (site token) |
| **Telegram Bot** | Timo's mobile alert surface | Bot API (bot token) |
| **Gmail** | Auto-rejection emails | OAuth via n8n node |
| **GitHub Models API** | LLM for scoring and extraction | OpenAI-compatible (PAT token) |
| **Playwright MCP** | Visual browser automation fallback | MCP server running locally |

---

## LLM Setup — GitHub Models (Free)

We use GitHub Models as the free LLM provider. It is fully OpenAI SDK-compatible.

```
Base URL: https://models.github.ai/inference
Model: openai/gpt-4o-mini  (fast, free, sufficient for structured scoring)
Fallback: openai/gpt-4o    (if reasoning needs to be stronger)
Auth: GitHub Personal Access Token (PAT) with models:read scope
SDK: standard OpenAI SDK or HTTP call — same format
```

In n8n, this is configured as an HTTP Request node or via the OpenAI node with custom base URL.

---

## Job Requirement Extraction Prompt

Run ONCE when a job is created/updated. Output stored in Notion.

```
SYSTEM: You are a recruiting assistant. Extract structured hiring requirements from job descriptions.
Output ONLY valid JSON, no markdown, no explanation.

USER: Extract the hiring requirements from this job description:

[JOB_DESCRIPTION]

Output this exact JSON structure:
{
  "job_id": "[MANATAL_JOB_ID]",
  "title": "",
  "required_languages": [],
  "location_requirement": "",
  "remote_ok": true/false,
  "seniority_level": "junior|mid|senior|lead|executive",
  "hard_skills": [],
  "soft_requirements": [],
  "industry_context": "",
  "hard_disqualifiers": []
}
```

---

## CV Scoring Prompt

Run for EACH candidate. Receives CV text + stored job requirement JSON.

```
SYSTEM: You are a senior recruiter scoring candidates for fit. Be direct and concise.
Output ONLY valid JSON, no markdown, no explanation.

USER: Score this candidate against the job requirements.

JOB REQUIREMENTS:
[STORED_JOB_JSON]

CANDIDATE CV:
[CV_TEXT]

Score each dimension 1-5, then compute the weighted total:
- skills_match (weight 0.30): how well skills and experience match the hard requirements
- language_fit (weight 0.25): does the candidate meet the language requirement exactly
- location_fit (weight 0.20): location, timezone, remote/onsite alignment
- seniority_fit (weight 0.15): candidate level vs required level (over/under both score lower)
- career_stability (weight 0.10): tenure patterns, gaps, trajectory

Output this exact JSON:
{
  "scores": {
    "skills_match": 0,
    "language_fit": 0,
    "location_fit": 0,
    "seniority_fit": 0,
    "career_stability": 0
  },
  "weighted_total": 0.0,
  "tier": "SHORTLIST|REVIEW|REJECT",
  "hard_disqualifier_triggered": true/false,
  "disqualifier_reason": "",
  "fit_summary": "",
  "gap_summary": "",
  "rejection_language": "en|de|fr|it|ar"
}
```

Tier logic: 4.0-5.0 = SHORTLIST, 2.5-3.5 = REVIEW, 1.0-2.0 AND hard_disqualifier_triggered = REJECT

---

## Notion Structure (Simple, Demo-Grade)

### Database 1: Job Requirements
| Field | Type | Notes |
|---|---|---|
| Manatal Job ID | Text (title) | Key for lookup |
| Job Title | Text | |
| Requirements JSON | Text | Full JSON blob from extraction prompt |
| Last Updated | Date | |

### Database 2: BD Pipeline
| Field | Type |
|---|---|
| Company | Text (title) |
| Signal | Text (funding round description) |
| Warmth | Select (Warm / Cold) |
| Suggested Action | Text |
| Week | Date |
| Status | Select (New / Contacted / Pass) |

---

## Test CVs for System 1 Validation

### CV-1: Perfect Match (expected SHORTLIST, score ~4.5)
**Role:** Sales & Clinical Rep at Sevika Medical AG (German-speaking Switzerland, medical device sales)

```
Name: Klaus Müller
Location: Zürich, Switzerland
Languages: German (native), English (professional)

Experience:
- 5 years as Medical Device Sales Rep, Straumann Group, Zürich (2019-2024)
  Sold orthopedic implants to surgeons and hospital management in Deutschschweiz
  Achieved 120% of quota for 3 consecutive years
- 2 years as Junior Sales Rep, B. Braun Melsungen AG, Bern (2017-2019)
  Surgical consumables, OR presence and training

Education: BSc Biology, University of Bern

Skills: Medical device sales, OR accompaniment, surgeon relationships, Swiss German
```

---

### CV-2: Strong but Wrong Language (expected REVIEW, score ~3.0)
**Role:** Sales & Clinical Rep (German required)

```
Name: Marco Rossi
Location: Milan, Italy (open to relocation)
Languages: Italian (native), English (fluent), French (conversational). No German.

Experience:
- 6 years Medical Device Sales, Medtronic Italy
  Orthopedic and spine surgical sales
  Strong OR presence, surgeon network across Northern Italy
- 2 years Clinical Specialist, Zimmer Biomet

Education: MSc Biomedical Engineering, Politecnico di Milano
```

---

### CV-3: Right Field, Too Junior (expected REVIEW, score ~2.8)
**Role:** Leiter Core Banking (senior leadership, 3 teams, 15 people)

```
Name: Anna Keller
Location: Zürich, Switzerland
Languages: German (native), English (fluent)

Experience:
- 2 years Core Banking Analyst, Raiffeisen Switzerland (2022-2024)
  Worked on Avaloq migration project, testing and documentation
- 1 year IT Support, cantonal bank (2021-2022)

Education: BSc Computer Science, ZHAW

Skills: Avaloq, SQL, banking IT basics
```

---

### CV-4: Career Changer (expected REVIEW/REJECT, score ~2.0)
**Role:** PE Investment Professional (due diligence, portfolio value creation)

```
Name: Sophie Dubois
Location: Geneva, Switzerland
Languages: French (native), English (fluent), German (basic)

Experience:
- 4 years Marketing Manager, FMCG startup, Geneva
  Brand strategy, campaign management, social media
- 2 years Content Creator, freelance

Education: BA Communications, University of Geneva

Note: Looking to transition into finance. Completed CFA Level 1.
```

---

### CV-5: Hard Fail — Auto Reject (expected REJECT, score ~1.0)
**Role:** Rechtsanwalt Banking & Tech (German required, Switzerland)

```
Name: Priya Sharma
Location: Mumbai, India
Languages: Hindi (native), English (fluent). No German.

Experience:
- 5 years Software Engineer, TCS Mumbai
  Java backend development, banking software
- 2 years IT Project Manager

Education: BTech Computer Science, IIT Bombay

Note: Interested in relocating to Europe for a legal or tech role.
```

---

### CV-6: Borderline — Force Human Review (expected REVIEW, score ~3.2)
**Role:** Digital Marketing Manager at CDP Swiss AG (Google/Meta Ads, Medical Beauty, Zürich)

```
Name: Laura Meier
Location: Basel, Switzerland
Languages: German (native), English (fluent)

Experience:
- 3 years Digital Marketing Manager, Online Retailer, Basel (2021-2024)
  Google Ads, Meta Ads, email marketing. E-commerce focus, not medical/beauty.
  Managed CHF 200k/month ad budget
- 1 year Marketing Assistant, agency (2020-2021)

Education: BA Marketing, University of Basel

Note: No Medical Beauty or health sector experience. Strong on technical skills.
```

---

## Architecture Notes

- **n8n is the orchestration layer** for all 4 systems. All logic lives in n8n workflows.
- **Manatal webhooks** fire into n8n. n8n calls Manatal API to read/write data.
- **Notion** stores the job requirement JSONs and the BD pipeline. Simple key-value pattern.
- **Trello and Webflow** are write-only targets from n8n. Manatal is always source of truth.
- **GitHub Models** is called from n8n via HTTP Request node (OpenAI-compatible format).
- **Telegram** is called from n8n via Telegram node. No separate platform needed.
- **Playwright MCP** is available for visual interaction with n8n or other tools if API access is blocked or insufficient.

## Important Constraints

- This is a demo. Prefer working over perfect.
- When in doubt, use n8n HTTP Request nodes rather than custom code.
- Document every workflow with a short description at the top of each n8n workflow.
- All credentials come from environment variables defined in the .env file.
- Store the .env file path and never hardcode credentials.
- If Manatal API is unavailable (trial plan restrictions), use Playwright to interact with Manatal UI as fallback.