# Hiring Agent — Gunia Consulting Automation

A fully automated hiring pipeline built for an executive search firm in the DACH region. 6 systems merged into a single n8n workflow.

**Stack:** n8n (self-hosted on Azure) · Notion · GitHub Models (GPT-4o-mini) · Trello · Webflow · Telegram · Gmail

---

## What It Does

| System | Flow | Status |
|---|---|---|
| **1 — Intake + Scoring** | n8n form → Notion → LLM scores CV on 5 dimensions → SHORTLIST / REVIEW / REJECT → Telegram alert or Gmail rejection | ✅ |
| **1b — Admin Dashboard** | Webhook-served SPA (Alpine.js + Tailwind) — candidate list, scores, manual stage control | ✅ |
| **2 — Trello Sync** | Every minute: reads Notion Candidates → creates/moves Trello cards by stage | ✅ |
| **3 — Webflow Sync** | Every minute: reads Notion Job Requirements → syncs to Webflow CMS | ✅ |
| **4 — BD Pipeline** | Weekly: Tavily searches DACH funding news → LLM classifies leads → Notion BD Pipeline | ✅ |
| **Job Req Extraction** | Hourly: LLM extracts structured requirements JSON from job descriptions | ✅ |

---

## Architecture

```
Candidate submits form (n8n)
        ↓
Notion Candidates DB (row created)
        ↓
GitHub Models (GPT-4o-mini) scores CV
        ↓
Score ≥ 4.0  →  Telegram alert
Score 2.5–3.9 →  Review queue (no action)
Score < 2.5 + disqualifier  →  Gmail rejection
        ↓
Trello card synced within 1 minute
```

Webflow shows the public job board. The admin dashboard (served by n8n itself) is the internal recruiter view.

---

## Scoring Dimensions

| Dimension | Weight |
|---|---|
| Skills & experience match | 30% |
| Language fit | 25% |
| Location & availability | 20% |
| Seniority alignment | 15% |
| Career stability | 10% |

**Hard safeguards:** never auto-reject anyone scored ≥ 2.5. Auto-rejection only fires when score is low AND a hard disqualifier is explicitly triggered.

---

## Files

| File | Purpose |
|---|---|
| `workflow_trial.json` | Full 79-node workflow — import this into n8n |
| `workflow_selfhosted.json` | Pre-transformed version with self-hosted credential IDs (old instance) |
| `CLAUDE.md` | Complete session context: all IDs, credentials map, known bugs, pending work |
| `GC_context.md` | Project brief, scoring rubric, LLM prompts, 6 original test CVs |
| `BUILD_PLAN.md` | Full build history, bug log, test results, architecture decisions |
| `GC_setup.md` | Setup guide: accounts, MCP config, Notion/Trello/Webflow setup steps |
| `TEST_CVS_EDGE_CASES.md` | 7 additional edge-case CVs for System 1 validation |
| `DASHBOARD_PREVIEW.html` | Static preview of the admin dashboard UI |

---

## Deploying to a New n8n Instance

1. Recreate the 7 credentials in n8n (values in `.env`, not committed):
   - Notion (notionApi)
   - GitHub Models (httpBearerAuth)
   - Telegram (telegramApi)
   - Gmail (gmailOAuth2)
   - Trello (trelloApi)
   - Webflow (webflowApi)
   - Tavily (httpHeaderAuth)

2. Note the new credential IDs n8n assigns, then run the transformation script to remap them into `workflow_trial.json` → new `workflow_selfhosted.json`

3. Import via REST API:
   ```
   PUT {N8N_BASE_URL}/api/v1/workflows/{id}
   X-N8N-API-KEY: {your_api_key}
   ```

4. Share the 3 Notion databases with the n8n integration in Notion UI (Settings → Connections)

5. Activate the workflow

---

## Test Results

13 CVs tested live against real GitHub Models calls (6 original + 7 edge cases). All routing correct. Hard safeguards verified across all runs.
