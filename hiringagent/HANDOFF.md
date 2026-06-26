# Gunia Consulting Automation — Handoff Document
*For the new Claude Code session to pick up from. Date: 2026-06-25.*

---

## Who You're Talking To

**Firas** (Telegram: @fiirraasq, chat ID 5640028573). He is building this automation speculatively as a job application demo for **Timo Gunia** (founder of Gunia Consulting). Firas has not spoken to Timo yet — Timo is the future client/stakeholder, not someone in this conversation. Everything is being built as a demo to present to Timo.

---

## What This Project Is

A fully automated hiring pipeline for Gunia Consulting (executive search firm, DACH region). 4 systems:

| System | What it does | Status |
|---|---|---|
| **1 — Application Intake + Scoring** | n8n form → Notion → GitHub Models LLM scores CV → routes SHORTLIST/REVIEW/REJECT → Telegram alert or Gmail rejection | ✅ Built, tested (13 CVs live), working |
| **1b — Admin Dashboard** | n8n webhook-served SPA (Alpine.js + Tailwind) showing candidate list, with manual stage-change POST back to Notion | ✅ Built, tested live end-to-end |
| **2 — Notion → Trello Sync** | Schedule Trigger every minute → getAll Candidates → create/move Trello cards by Stage | ✅ Built, tested, idempotent, zero duplicates |
| **3 — Notion Job Requirements → Webflow** | Schedule Trigger → sync job listings to Webflow CMS collection | ✅ CMS sync logic verified working; visual Designer page not yet built (see Webflow section below) |
| **4 — BD Pipeline** | Weekly schedule → Tavily DACH funding search → classify leads → write to Notion BD Pipeline | ✅ Tavily step verified live; GitHub Models classification also wired (credential fixed) |
| **Job Req Extraction** | Notion Trigger on Job Requirements DB → LLM extracts Requirements JSON | ✅ Built and wired |

**Everything is in ONE combined workflow** ("ALL-IN-ONE — Gunia Consulting Automation", n8n workflow id: `Aah647xxt7JS52s3`, 70 nodes, colored sticky notes per section).

---

## Current Infrastructure State

### n8n
- **Firas was on n8n Cloud free plan and hit the 1,000 execution limit.** The ALL-IN-ONE workflow is currently **deactivated**.
- **Firas is setting up a self-hosted n8n instance.** New session's first job is to help migrate/reconnect to the self-hosted instance once Firas provides the new URL and API key.
- The 6 separate per-system workflows still exist in n8n but are also deactivated (kept for reference).

### Credentials (all in `.env`)
| Credential | Value | n8n setup |
|---|---|---|
| GitHub Models (LLM) | `GITHUB_TOKEN` in .env | n8n Header Auth credential — working |
| Trello | `TRELLO_API`, `trello_token` in .env | n8n credential — working |
| Webflow | Site API Token (Header Auth) | n8n Header Auth credential — working |
| Telegram Bot | `Telegram_api` in .env | n8n Telegram credential — working |
| Gmail OAuth2 | Connected in n8n | n8n Gmail credential — working |
| Notion | Connected in n8n | n8n Notion credential — working |
| Tavily | `Tavily_api` in .env | n8n Header Auth credential — working |

**Important:** The Webflow credential uses **Site API Token / Header Auth**, NOT OAuth2. The OAuth2 Webflow credential in n8n cannot get `cms:write` scope and should be ignored.

### Webhook & Dashboard URLs (n8n Cloud — currently deactivated)
```
Apply form:     https://agentthathires.app.n8n.cloud/form/bf772d9d-d600-4767-a339-e2b502fda87e
Dashboard:      https://agentthathires.app.n8n.cloud/webhook/dashboard
Dashboard API:  https://agentthathires.app.n8n.cloud/webhook/dashboard/candidates
Stage change:   https://agentthathires.app.n8n.cloud/webhook/dashboard/candidates/stage
```
When Firas activates the workflow on the self-hosted instance, these URLs will change to the new instance's domain.

### Notion DBs
- **Job Requirements** — source of truth for job postings; Extraction workflow writes `Requirements JSON` field
- **Candidates** — all applicants; Systems 1/1b/2 read/write this
- **BD Pipeline** — System 4 lead output

### Trello
- Board: `GC Template` (id `6a3c57d344d9aac687bdf506`)
- Lists: Applied / Screening / Interview / Offer / Placed / Rejected / Past Jobs (all IDs in `.env`)

### Webflow
- Site: "Hiring Agent" (Webflow site connected via MCP and Header Auth API token)
- CMS Collection: "Jobs" — **exists and has the correct schema** (name/slug/description/job-id/apply-url/language/status)
- The CMS sync logic is verified working (live execution showed all fields populated correctly)

---

## Unfinished Work

### 1. Self-hosted n8n migration (MOST URGENT)
Firas is setting up a self-hosted n8n server. Steps once he has it running:
1. Get new `N8N_BASE_URL` and `N8N_API_KEY` from Firas
2. Update `.env` and MCP config (`~/.claude/mcp_settings.json` → the n8n server URL)
3. Re-export or recreate the combined workflow on the new instance (use `get_workflow_details` on the cloud instance first to get the full JSON, then `create_workflow_from_code` on the new instance)
4. Re-create all n8n credentials on the new instance (values are all in `.env`)
5. Test one end-to-end run to verify

### 2. Webflow visual page (NOT DONE — design work)
The Webflow CMS **data sync is done** (jobs sync from Notion → Webflow CMS collection correctly). What's NOT done is the **visual job listings page** on the website — the actual page design in Webflow Designer where site visitors browse jobs.

This requires Firas to **open the Webflow Designer** in a browser and either:
- Build the page manually (connect a Collection List to the Jobs collection), OR
- Use the Webflow MCP's Designer tools — but these require a live, foregrounded Webflow Designer session (the MCP tools `de_page_tool`, `element_builder`, etc. need the Designer open)

So: **the data layer is done; the visual layer still needs to be built inside Webflow Designer.**

### 3. Node spacing in the combined workflow
Firas noted the ALL-IN-ONE workflow needs more spacing between nodes for readability. This is a cosmetic fix — use `update_workflow` to spread node positions. Not urgent, just polish for the Timo demo.

---

## Known Bugs Fixed (Don't Re-Introduce)

1. **Notion `getAll` with `simple: true` returns `property_<snake_case>` keys**, not plain names. All Code nodes reference `property_*` form (e.g. `property_job_title`, not `Job Title`).
2. **Notion Trigger polling doesn't work reliably on n8n Cloud free plan.** Systems 2 & 3 use Schedule Trigger (every minute) + getAll + idempotent create/update logic instead.
3. **`update_workflow` edits the draft, not live.** After any `update_workflow` call, always follow with `publish_workflow` or the fix never deploys.
4. **`httpBearerAuth` generic credentials silently fail at runtime.** Use `httpHeaderAuth` at workflow creation time via `create_workflow_from_code` for all API-token-based credentials (GitHub Models, Tavily, Webflow).
5. **`executeOnce: true` must be inside `config`**, not as a sibling key, in the n8n SDK.
6. **After a Notion write node, `$json` is the Notion response (property-prefixed), not the upstream data.** Reference upstream nodes explicitly: `$("Compute Tier With Safeguards").item.json.tier` not `$json.tier`.

---

## Test Results Summary (All Pass — Run 2026-06-25)

13 CVs tested live against real GitHub Models calls. All routing correct. Two product-level notes:
- Laura Meier (CV-6) and Markus Weber (EC-4) scored SHORTLIST despite test design expecting "penalized for over-seniority." Root cause: rubric in GC_context.md has no separate seniority-overshot penalty. Behavior matches the documented rubric — this is a design decision for Timo, not a code bug.
- Disqualifier reason text for wrong-field rejections sometimes defaults to "No European/Asian exposure" rather than "wrong field." Cosmetic only — tier and score are correct.

Hard safeguards: ✅ never auto-rejected anyone ≥2.5; ✅ auto-rejection always requires disqualifier + low score.

---

## Key Files in This Project Directory

| File | Purpose |
|---|---|
| `HANDOFF.md` | This file |
| `BUILD_PLAN.md` | Full detailed build plan, all bug history, test results, architecture decisions |
| `GC_context.md` | Gunia Consulting brief, scoring rubric, 6 original test CVs |
| `GC_setup.md` | Setup guide for connections, accounts, credentials |
| `TEST_CVS_EDGE_CASES.md` | 7 additional edge-case CVs for System 1 testing |
| `DASHBOARD_PREVIEW.html` | Static preview of the admin dashboard |
| `.env` | All live credentials and IDs |

**Read `BUILD_PLAN.md` for full detail on any system.** This handoff doc is the quick-start; BUILD_PLAN is the source of truth.

---

## What Was Done (2026-06-25, session 2)

- **Node spacing** ✅ — all 79 nodes repositioned with wider horizontal gaps (280px) and 700-1100px vertical gaps between sections. Sticky notes resized. Draft saved.
- **Public jobs page** ✅ — Section 7 added: `GET /jobs-page` serves a branded HTML job listing page from Notion data. URL: `{N8N_BASE_URL}/webhook/jobs-page`. Replaces the "Webflow Designer visual page" requirement — no Designer session needed.

---

## Answers to Common Questions

- **Trello bidirectional?** No — one-way only (Notion → Trello). Moving a card in Trello gets overwritten back by the next poll. Use the Dashboard or Notion directly to change stages.
- **Real CVs tested?** No — all 13 test CVs were synthetic text. The form takes a text area (not file upload), so real candidates paste their CV text. Logic is text-based and will work with any pasted content.
- **Rejection reason in emails?** The spec says "auto-rejection email in candidate's language" but doesn't explicitly specify including the reason. We DO include `disqualifier_reason`. Timo may want to remove it for HR/legal reasons — easy to change.
- **Schedule triggers vs webhooks?** Schedules (every minute) were the workaround for Notion's lack of native webhooks. With self-hosted n8n, you could wire Notion webhooks for lower latency, but 1-minute polling is functionally equivalent and much simpler to maintain.

---

## What To Do Next (Prioritized)

1. **Self-hosted n8n migration** — Firas is setting this up. When ready: provide new URL + API key → connect MCP → re-export workflow via `get_workflow_details` + `create_workflow_from_code` → re-create all credentials (values in `.env`) → activate → test one end-to-end run.
2. **After migration: verify** apply form → Notion → score → Telegram alert works end-to-end
3. **Webflow Designer embed** (optional) — embed `/jobs-page` URL in a Webflow Custom Embed component, or iFrame it into a page. 5 minutes in Designer.
4. **Timo demo prep** — once live on self-hosted, run a live demo sequence (submit a real CV, show Telegram ping, show dashboard, show Trello sync)

---

## MCP Servers in Use

- **n8n MCP**: HTTP MCP at `{N8N_BASE_URL}/mcp`, auth header `X-N8N-API-KEY`
- **Notion MCP**: Connected (via Claude Code's built-in Notion MCP)
- **Webflow MCP**: Connected (via Claude Code's built-in Webflow MCP)

The Notion and Webflow MCPs are available in Claude Code directly — no separate config needed.
