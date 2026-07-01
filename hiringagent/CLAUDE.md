# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

# Gunia Consulting — Hiring Agent Automation

A fully automated hiring pipeline for an executive search firm (DACH region). 6 systems merged into one n8n workflow. Stack: n8n (self-hosted on Azure) + Notion (database layer) + GitHub Models (LLM scoring) + Trello (client-facing kanban) + Webflow (public job board) + Telegram/Gmail (notifications).

---

## Systems Built

| System | What it does | Status |
|---|---|---|
| **1 — Intake + Scoring** | n8n form → Notion Candidates → GitHub Models scores CV (5 dimensions) → SHORTLIST/REVIEW/REJECT → Telegram alert or Gmail rejection | ✅ Built & tested (13 CVs live) |
| **1b — Admin Dashboard** | n8n webhook-served SPA (Alpine.js + Tailwind) — candidate list + manual stage change | ✅ Built & tested |
| **2 — Notion → Trello Sync** | Schedule every minute → getAll Candidates → create/move Trello cards by Stage | ✅ Built, idempotent, zero duplicates |
| **3 — Job Req → Webflow Sync** | Schedule → sync Job Requirements DB → Webflow CMS via HTTP Request + Site API Token | ✅ Field mapping verified; visual page pending |
| **4 — BD Pipeline** | Weekly → Tavily DACH funding search → GitHub Models classify → Notion BD Pipeline | ✅ End-to-end wired |
| **Job Req Extraction** | Notion trigger → LLM extracts requirements JSON from job description | ✅ Built |

**Everything lives in ONE combined workflow.** n8n workflow name: `ALL-IN-ONE — Gunia Consulting Automation`

---

## Current Infrastructure

### n8n — Self-Hosted (PRIMARY)
```
URL:          https://n8n.calmplant-7938ba96.switzerlandnorth.azurecontainerapps.io
MCP JWT:      eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...AxDjdBFm0LSpc5vWJP1_FkvCrZA4shuVIVkYq8qAGvo
REST API key: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...FpvbGbA_Q5UlW4P_drJxkUfR3BpxcdH9tKf_qkH92WU
```
Self-hosted workflow ID: `NicSPvWmLuftVZPl` (79 nodes, imported 2026-06-30, active).

Use `X-N8N-API-KEY` header for all REST API calls. The MCP JWT is for the MCP server only.

### n8n — Trial Cloud (INACTIVE — 1k execution limit exhausted)
```
URL: https://agentthathires.app.n8n.cloud
```
Original workflow ID: `Aah647xxt7JS52s3`. Keep for reference; don't run anything here.

---

## n8n Build Protocol (mandatory sequence)

Before writing any workflow code, always call these tools in order:

1. `get_sdk_reference` — do not guess SDK syntax
2. `get_workflow_best_practices` for each relevant technique (e.g. "scheduling", "chatbot", "web_app")
3. `search_nodes` for each service/utility needed
4. `get_node_types` with ALL node IDs and their discriminators (resource/operation/mode)
5. `explore_node_resources` for any parameter showing `@searchListMethod` or `@loadOptionsMethod`
6. `create_workflow_from_code` or `update_workflow`, then **always** `publish_workflow`

The last step is critical: `update_workflow` only edits the draft; `publish_workflow` deploys it live.

---

## Credentials on Self-Hosted n8n

| Credential name | Type | n8n ID | Notes |
|---|---|---|---|
| Notion account | notionApi | `8YeVv6I6xoj2sxdo` | |
| Github Models | httpBearerAuth | `COyZQeK4JVkMTAB7` | Must be wired at creation time, not via update |
| Telegram account | telegramApi | `CB36C1NtN9zu2VZ0` | |
| Gmail account | gmailOAuth2 | `hMi1TRp2kJV4cALQ` | |
| Trello account | trelloApi | `Y1DpjRDdKUmTCJmy` | |
| Webflow account | webflowApi | `jv0LHhty8BQfUsKK` | OAuth only — do NOT use for CMS writes; see Bug #8 |
| Header Auth account (Tavily) | httpHeaderAuth | `oHhDK9lX4HoYCv0s` | Also used for Webflow Site API Token |

**Important:** "Header Auth account" = Tavily. "Header Auth account 2" does not exist (GitHub Models uses httpBearerAuth, which must be wired at creation time — see Bug #4).

---

## Notion Databases

All three are in the "GC Automation" Notion workspace.

| Database | ID |
|---|---|
| Candidates | `ae7181fb-8cd0-452c-8cf0-290072fb5bf3` |
| Job Requirements | `a2c88e81-917c-41c0-9172-63cbece0089f` |
| BD Pipeline | `8f1b5e93-e5cd-4acf-a254-76c7018367a5` |

The self-hosted n8n uses Notion integration **"azureclaudecode"** (integration ID: `38aebf8c-efff-81b8-be4b-0027ef296490`). All 3 databases must be shared with this integration in Notion settings (Settings → Connections).

Claude Code's own Notion MCP uses a separate integration and can read all 3 databases independently.

---

## Key External IDs

```
Trello board:           6a3c57d344d9aac687bdf506
Trello list Applied:    6a3c57e43e924562febb42fc
Trello list Screening:  6a3c57e5d645985afe7f337d
Trello list Interview:  6a3c57e7a135851fe91415cd
Trello list Offer:      6a3c57e83ce569cdb352c45d
Trello list Placed:     6a3c57ea30d0b970181c4cb3
Trello list Rejected:   6a3c57eb51f11392c9bb33e0
Trello list Past Jobs:  6a3c57ed56562dbb82e1f043

Telegram alert chat ID: 5640028573
GitHub Models base URL: https://models.github.ai/inference
GitHub Models model:    openai/gpt-4o-mini
```

---

## Webhook URLs (self-hosted — update once workflow is active)

Once the self-hosted workflow is activated, URLs will be:
```
Apply form:        {N8N_BASE_URL}/form/{form-path}
Dashboard:         {N8N_BASE_URL}/webhook/dashboard
Dashboard API:     {N8N_BASE_URL}/webhook/dashboard/candidates
Stage change:      {N8N_BASE_URL}/webhook/dashboard/candidates/stage
Jobs page:         {N8N_BASE_URL}/webhook/jobs-page
```

---

## Scoring Logic (do not change without explicit instruction)

| Dimension | Weight |
|---|---|
| skills_match | 30% |
| language_fit | 25% |
| location_fit | 20% |
| seniority_fit | 15% |
| career_stability | 10% |

Tiers: `4.0–5.0 = SHORTLIST` → Telegram | `2.5–3.5 = REVIEW` → queue | `1.0–2.0 + hard disqualifier = REJECT` → Gmail

Hard safeguards: never auto-reject anyone ≥2.5; auto-rejection requires both low score AND `hard_disqualifier_triggered: true`.

The `rejection_language` field is constrained to the Notion select enum: `en | de | fr | it | ar`. The scoring prompt must instruct the LLM to fall back to `"en"` for any other detected language (e.g. Spanish) — otherwise the Notion write fails silently.

---

## Known Bugs — Do Not Re-Introduce

1. **`getAll` with `simple: true` returns `property_<snake_case>` keys**, not plain names (e.g. `property_job_title` not `Job Title`). All Code nodes must use the `property_` form.

2. **Notion Trigger polling is unreliable on n8n Cloud free plan.** Systems 2 & 3 use Schedule Trigger (every minute) + getAll + idempotent logic instead. Do not switch back to Notion Trigger.

3. **`update_workflow` edits the draft, not live.** Always follow `update_workflow` with `publish_workflow` or changes won't deploy.

4. **`httpBearerAuth` generic credentials silently fail at runtime when attached via `update_workflow`.** For API-token-based services (GitHub Models, Tavily), use `httpHeaderAuth` wired at workflow creation time (`create_workflow_from_code`).

5. **`executeOnce: true` belongs inside `config`, not as a sibling key** in n8n SDK node definitions. Wrong placement causes item-count multiplication (15 → 90 → 720) on repeat fetches.

6. **After a Notion write node, `$json` is the Notion response, not upstream data.** Reference upstream nodes explicitly: `$("Compute Tier With Safeguards").item.json.tier` — never bare `$json.tier` after a Notion write.

7. **Both architectures (combined + separate workflows) write to the same Notion/Trello/Webflow data.** Never activate both sets simultaneously — duplicate writes and race conditions result.

8. **Webflow OAuth node (`webflowApi` credential) can never acquire `cms:write` scope** — the OAuth app only requests read-level scopes; reconnecting does not fix this. All Webflow CMS writes must go through HTTP Request nodes using the Webflow **Site API Token** passed as a Header Auth credential. The `webflowApi` credential is kept for reference only. Additionally, the Webflow site must be published at least once before CMS item publishing works (a 409 "site not published" error blocks writes on a never-published site).

---

## Pending Work

1. **Notion database sharing** (BLOCKER for E2E test on self-hosted): Share all 3 databases with the "azureclaudecode" integration in Notion UI (Settings → Connections on each database).

2. **Full E2E test on self-hosted**: After Notion sharing is fixed, re-run the test form submission. Expected: Application Form ✅ → Extract Job ID ✅ → Create Candidate Row (Notion) ✅ → scoring → Telegram/Gmail routing.

3. **Webflow embed (optional polish)**: The n8n `/jobs-page` endpoint already serves a branded HTML job listings page directly from Notion data (built 2026-06-25, no Webflow Designer needed). If a fully Webflow-native page is wanted, embed that URL in a Webflow Custom Embed component — ~5 minutes in Designer.

4. **Activate workflow on self-hosted**: Once E2E test passes, activate workflow `NicSPvWmLuftVZPl`.

---

## MCP Servers Active

| Server | Config key | What it's for |
|---|---|---|
| `n8n-mcp` | HTTP MCP, JWT Bearer auth | Build/test/run workflows on self-hosted n8n |
| `notion` | Built-in Claude Code MCP | Read/write Notion databases directly |
| `webflow` | Built-in Claude Code MCP | Read/write Webflow CMS |

The MCP JWT (`N8N_MCP_JWT`) is for Claude Code's MCP connection. The REST API key (`N8N_API_KEY`) is for direct `PUT /api/v1/workflows/{id}` calls — used during the import since MCP tools don't expose raw credential binding edits.

---

## File Map

| File | Purpose |
|---|---|
| `CLAUDE.md` | This file — project context for Claude Code sessions |
| `HANDOFF.md` | Quick-start summary written after session 2; useful for picking up state mid-migration |
| `GC_context.md` | Full project brief: scoring rubric, LLM prompts, 6 original test CVs |
| `GC_setup.md` | Original setup guide — **partly stale**: Manatal and Playwright sections are obsolete (both dropped); credential/account sections are still accurate |
| `BUILD_PLAN.md` | Complete build history, bug log, test results, architecture decisions |
| `TEST_CVS_EDGE_CASES.md` | 7 additional edge-case CVs for System 1 testing |
| `DASHBOARD_PREVIEW.html` | Static preview of the admin dashboard UI |
| `.env` | All live credentials, IDs, and workflow references |
| `workflow_trial.json` | Full exported workflow from n8n Cloud (79 nodes, credential bindings) |
| `workflow_selfhosted.json` | Transformed version with self-hosted credential IDs/types — what was imported |
| `WORKFLOW_EXPORT.json` | Additional workflow export snapshot (check git log for context) |

`node_modules/` exists (Playwright package was installed early in the project) but **Playwright is not used** — see BUILD_PLAN §3. Ignore it.

---

## Test Results (2026-06-25, all live against real GitHub Models)

13 CVs tested (6 original + 7 edge cases). All routing correct. Hard safeguards verified: ✅ zero auto-rejections at ≥2.5; ✅ auto-rejection always requires disqualifier + low score.

Two open design questions (not bugs):
- Laura Meier (CV-6) and Markus Weber (EC-4) scored SHORTLIST despite test intent of "penalize for over-seniority." Root cause: rubric has no seniority-overshoot dimension separate from `seniority_fit` — the model behaves correctly per the literal rubric. Flagged for Timo as a product decision about whether to add an overshoot penalty.
- Disqualifier text for wrong-field cases sometimes says "No European/Asian exposure" instead of "wrong field" — cosmetic, tier/score correct either way.
