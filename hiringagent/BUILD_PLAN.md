# Gunia Consulting Automation — Build Plan
*Written after a full re-audit of all connections and a check against current n8n SDK/build-technique documentation.*

---

## 1. Connection status (re-verified live, just now)

| Connection | Status |
|---|---|
| GitHub Models (LLM) | ✅ live, tested |
| n8n MCP | ✅ live |
| n8n credential: Notion | ✅ connected |
| n8n credential: Trello | ✅ connected |
| n8n credential: Webflow OAuth2 | ✅ connected |
| n8n credential: Gmail OAuth2 | ✅ connected |
| Telegram bot | ✅ live, chat ID captured |
| Trello API | ✅ live |
| Webflow site "Hiring Agent" | ✅ exists, MCP sees it |
| Notion workspace (GC Automation: Job Requirements, BD Pipeline, Candidates) | ✅ created |
| n8n credential: Tavily (Header Auth) | ✅ connected |
| Manatal | ❌ permanently unavailable (confirmed by Firas directly with Manatal) — replaced, see §2 |

**Nothing is missing for any of the 4 systems.** Full setup is complete.

---

## 2. Manatal replacement — final architecture

Manatal isn't coming back, so it's fully replaced by tools already wired up. No custom hosting, no Playwright, no new accounts:

| Manatal's role | Replacement | Why this works |
|---|---|---|
| Candidate database / source of truth | **Notion "Candidates" DB** (already built) | Already wired into n8n as a real credential |
| Application intake (web form) | **n8n Form Trigger node** | n8n hosts the form itself at a public URL — this *is* the "own small app connected by webhook" idea, with zero extra infrastructure |
| Admin dashboard (Manatal's UI for Timo) | **Custom HTML/JS dashboard served directly from an n8n webhook** | n8n has a documented pattern (`web_app` technique) for serving a full SPA — Alpine.js + Tailwind via CDN, data fetched from Notion, rendered server-side in a Code node, returned via `respondToWebhook`. This gives us a genuinely custom-coded dashboard with **no Vercel/Render/hosting account needed** — it lives inside the same n8n workflow. |
| Webhooks firing on candidate events | **The intake workflow itself** — form submit → store to Notion → continue straight into scoring in the same execution | Cleaner than polling; mirrors "Manatal webhook fires → n8n receives it" exactly, just with our own webhook instead of Manatal's |

This means System 1 stays a single coherent n8n workflow (form → store → score → route) instead of two systems glued by a webhook we don't control.

---

## 3. Playwright — verdict: not needed

Checked every platform in scope:
- n8n: full MCP/SDK coverage for building workflows (no UI needed)
- Notion, Webflow: full MCP coverage (read + write)
- Trello, Telegram, GitHub Models, Gmail: full REST API / native n8n node coverage
- Manatal: dropped entirely (was the only reason Playwright was ever proposed)

There is no remaining platform that requires UI-clicking. The only thing Playwright would add is the ability to take cosmetic screenshots of the n8n canvas for a demo deck — purely optional polish, not a functional gap. Recommend skipping it unless you specifically want canvas screenshots for a presentation later.

---

## 4. Build plan by system

### System 1 — Application Intake → Ranked Shortlist (priority, build first)
Single n8n workflow:
1. **Form Trigger** (public intake form: Name, Email, Job ID dropdown, CV text)
2. **Notion node**: insert row into Candidates (Stage=Applied, Tier=Unscored) — raw-data-first, per n8n form best practices
3. **Notion node**: look up Job Requirements row by Job ID → get stored Requirements JSON
4. **HTTP Request** to GitHub Models (scoring prompt from GC_context.md, structured JSON output, temperature 0–0.2)
5. **Code node**: parse JSON, compute tier
6. **Notion node**: update Candidates row (Score, Tier, Reasoning, Stage)
7. **Switch** (fallbackOutput: extra) on tier:
   - SHORTLIST → Telegram message to alert chat ID
   - REJECT + disqualifier → Gmail send (language-matched template)
   - REVIEW / fallback → no auto-action, just sits in Notion queue

Separate small workflow: **Job Requirement Extraction** — Notion Trigger on Job Requirements DB (new/edited row with empty Requirements JSON) → GitHub Models extraction prompt → write JSON back. Runs once per job, independent of candidate flow.

Test against the 6 sample CVs in GC_context.md once built. Job postings for the test will come from the real live postings at guniaconsulting.com/jobs (matched to each CV's role) rather than drafted ones — fetch via WebFetch when we reach testing, fall back to Playwright if the page needs JS rendering to see listings.

### System 1b — Admin Dashboard (can build in parallel with System 1's scoring logic)
- Webhook-served SPA per the `web_app` pattern: `GET /dashboard` renders candidate list/board (Alpine.js + Tailwind, no build step)
- Sibling JSON API routes on the same workflow: `GET /dashboard/candidates`, `POST /dashboard/candidates/stage` (for Timo to drag/move stage manually)
- Reads/writes go straight to the same Notion Candidates DB — single source of truth shared with System 1

### System 2 — Candidates ↔ Trello Sync (parallel-buildable once System 1's Notion schema is final)
- Notion Trigger (Candidates: new row / Stage changed) → Trello node → create/move card matching Stage→List mapping
- Needs: Trello "GC Template" board with the 6 lists (Applied/Screening/Interview/Offer/Placed/Rejected) — not created yet, I'll do this now that the Trello credential works
- Direction: Notion → Trello only, same one-way rule as the original spec (just Notion instead of Manatal)

### System 3 — Job Requirements ↔ Webflow Job Board (parallel-buildable, independent of Systems 1/2)
- Notion Trigger (Job Requirements: new/updated/closed) → Webflow CMS node → create/update/unpublish item on the "Hiring Agent" site
- Needs: a "Jobs" CMS collection created on the Webflow site (site exists, collection doesn't yet) — I'll build this via the Webflow MCP

### System 4 — BD Pipeline (independent, lowest priority)
- Weekly Schedule Trigger → Tavily search (HTTP Request node, Header Auth credential) for DACH companies with recent funding → check hiring signal → cross-reference warm contacts → write to Notion BD Pipeline
- Resolved: Tavily key is live and wired into n8n as a Header Auth credential. No open decision left.

---

## 7. Testing & validation (mandatory before calling any system "done")

Testing isn't a final checkbox — it's how we know the scoring logic actually matches GC_context.md, not just that the workflow runs without erroring.

### System 1 scoring accuracy
- Run all **6 original CVs** from GC_context.md through the live workflow and confirm each lands on its expected tier (SHORTLIST/REVIEW/REJECT) and roughly its expected score band.
- **Author additional synthetic CVs to cover situations the original 6 don't**, e.g.:
  - A borderline 3.49 vs 3.51 case right at the REVIEW/SHORTLIST boundary
  - A candidate missing the required language but NOT hard-disqualified (tests the "never auto-reject 2.5+" safeguard directly)
  - A candidate who is overqualified/over-senior for the role (seniority_fit penalizing both directions)
  - A near-perfect candidate applying to the wrong job_id (tests that job-requirement lookup, not just CV quality, drives the score)
  - A CV in a non-English/non-German language to test `rejection_language` detection
  - A malformed/very short CV (garbage-in handling — should not crash the workflow or silently default to a high score)
- Verify the two hard safeguards from GC_context.md explicitly, not just trust the prompt:
  - No candidate scored ≥2.5 is ever auto-rejected
  - Auto-rejection only fires when score is low AND `hard_disqualifier_triggered` is true
- Use real job postings fetched from guniaconsulting.com/jobs (matched by role to each CV) rather than drafted descriptions, so the requirement-extraction step is tested against real input too.

### System 1b dashboard
- Confirm the dashboard reflects live Notion data after a test candidate is scored (no stale cache).
- Confirm manual stage changes from the dashboard write back to Notion correctly.

### System 2 (Trello)
- Confirm a new Notion candidate creates a card in the right list, and a Stage change moves the card.

### System 3 (Webflow)
- Confirm a new/edited/closed Job Requirements row correctly creates/updates/unpublishes the matching Webflow CMS item.

### System 4 (BD pipeline)
- Trigger one manual run and confirm at least one realistic company lands in Notion BD Pipeline with a real signal and warmth classification — not just that the Tavily call returns 200.

If a test reveals a scoring or logic mismatch, the fix goes into the prompt/workflow, then **rerun the full CV set**, not just the one case that failed — a prompt tweak can shift other scores.

---

## 8. Bugs found and fixed during live testing (2026-06-24/25)

Building correctly and testing live are different things — these were only caught by actually running the workflows against real data:

1. **Notion Trigger (polling) is not a supported recurring production trigger on this n8n plan.** Systems 2 and 3 were originally built with dual `notionTrigger` nodes (added/updated events). They activated without error and even fired once, but never polled again — `get_workflow_details` confirmed via `triggerInfo: "no production triggers... can only be executed in manual mode"`. **Fix:** rebuilt both as Schedule Trigger (every minute) + `getAll` + idempotent create-or-sync logic. No trigger-node dependency, no missed-update risk, and idempotent so re-running never duplicates.
2. **`databasePage → getAll (simple: true)` does not return plain property names.** It returns `property_<snake_case>` keys (e.g. `"Trello Card ID"` → `property_trello_card_id`, `"Job Title"` → `property_job_title`) — different from the Notion Trigger node's simple output, which does use plain names. This silently broke every Code node that read getAll output by plain property name across System 1, System 1b, System 2, System 3, and Job Requirement Extraction. **Fix:** corrected all affected field references to the `property_` form. Verified live afterward.
3. **Consequence of bug #1+#2 together:** before the fix, System 2 mis-detected "no card exists" on every single poll and created a **new duplicate Trello card every minute**. Caught live, 5 duplicates deleted, root cause fixed, re-verified clean (single card, correct create + correct stage-move, zero duplicates on repeat runs).
4. **Webflow OAuth2 credential is missing the `cms:write` scope** — confirmed via live execution error (`OAuthForbidden: missing scopes 'cms:write'`). System 3's logic is now verified correct up to the API call (live execution data showed correctly-populated name/slug/description/job-id/apply-url/language/status fields), but the actual Webflow write fails until the credential is reauthorized with that scope.

5. **`update_workflow` edits the draft, not the live version.** Found by re-testing the dashboard after a fix and seeing it unchanged: `get_workflow_details` showed `versionId` (draft, with the fix) differing from `activeVersionId` (live, still broken). Any `update_workflow` call on an already-published workflow MUST be followed by `publish_workflow` or the fix never actually deploys. Re-audited every published workflow afterward and republished the two (Dashboard, Extraction) that had drifted.

### Verified working live, end-to-end
- **System 1b** (Admin Dashboard): `GET /dashboard` renders correct candidate data (name, jobId, tier, stage) ✅; `POST /dashboard/candidates/stage` writes back to Notion, confirmed via direct fetch ✅
- **System 2** (Notion Candidates → Trello): create card in correct list ✅, move card on Stage change ✅, idempotent re-runs (no duplicates) ✅
- **System 3** (Notion Job Requirements → Webflow): field mapping verified correct via live execution data (name/slug/description/job-id/apply-url/language/status all populated correctly) ✅, actual Webflow write blocked on OAuth scope ❌
- **System 4** (BD Pipeline): Tavily search step executes live and returns real, current Swiss/DACH funding news (verified actual result content) ✅; fails downstream exactly at the GitHub Models classification step due to the missing credential, as expected ❌

### Still blocked — needs Firas
1. **n8n credential "GitHub Models"** (Bearer Auth, token = `.env` `GITHUB_TOKEN`) — blocks System 1 scoring, Job Requirement Extraction, System 4's lead classification.
2. **n8n credential "Telegram Bot"** (Telegram API, token = `.env` `Telegram_api`) — blocks System 1 from publishing at all (n8n refuses to activate without it).
3. **Webflow OAuth2 credential needs `cms:write` scope** — reauthorize the Webflow connection in n8n; the current grant only has read-level scopes.

Once these three are done, System 1's full CV test suite (6 original + 7 edge cases) and System 3/4's remaining live verification can run immediately.

---

## 9. Full CV test suite results (2026-06-25) — all 13 cases, run live against real GitHub Models calls

**6th bug found and fixed during this run:** the routing Switch and the Telegram/Gmail nodes read `$json.tier`/`$json.name`/etc., but by that point in the chain `$json` was the *Notion update node's response* (property-prefixed), not the scoring Code node's output — so SHORTLIST/REJECT never routed correctly; everything silently fell through to the no-op fallback. Fixed by referencing `$("Compute Tier With Safeguards").item.json.*` explicitly instead of bare `$json` after a Notion write. Verified fixed live (Telegram message actually delivered, confirmed via real Telegram API response).

**Also found:** `httpBearerAuth` generic credentials silently fail at runtime when attached to an HTTP Request node via any `update_workflow` path (`setNodeCredential`, `addNode`, or raw parameter overwrite) — confirmed via direct testing. Only attaching via `httpHeaderAuth` at workflow **creation** time (`create_workflow_from_code`) actually works. Rebuilt System 1, System 4, and Job Requirement Extraction using Header Auth credentials instead of Bearer Auth to work around this.

### Original 6 CVs (GC_context.md)
| CV | Expected | Actual | Result |
|---|---|---|---|
| Klaus Müller | SHORTLIST ~4.5 | SHORTLIST 4.65, Telegram sent ✅ | PASS |
| Marco Rossi | REVIEW ~3.0 | REVIEW 2.55 | PASS |
| Anna Keller | REVIEW ~2.8 | REVIEW 2.85 | PASS |
| Sophie Dubois | REVIEW/REJECT ~2.0 | REJECT 1.85, email sent | PASS (see quality note below) |
| Priya Sharma | REJECT ~1.0 | REJECT 1.85, correct disqualifier ("No German") | PASS |
| Laura Meier | REVIEW ~3.2 (designed to force human review despite strong skills) | **SHORTLIST 4.2** | **MISMATCH — see finding below** |

### 7 edge cases (TEST_CVS_EDGE_CASES.md)
| Case | Tests | Result |
|---|---|---|
| EC-1 Stefan Brunner | Near-4.0 boundary | SHORTLIST 4.25 — correct mechanism, model scored higher than my prediction |
| EC-2 Patrick Huber | Near-2.5 boundary | REVIEW 2.95 — correct |
| EC-3 Elena Rossi | Missing language, NOT disqualified (key safeguard test) | SHORTLIST 4.1, no disqualifier triggered — **safeguard held**: never rejected for a soft language gap |
| EC-4 Markus Weber | Overqualified, should be penalized | **SHORTLIST 4.55** — same systemic issue as Laura Meier, see finding below |
| EC-5 Sophie Bernard | Wrong job_id, total field mismatch | REJECT 1.95 — proves scoring uses the *looked-up job*, not just CV quality in the abstract |
| EC-6 Carlos Fernández | Non-EN/DE candidate, rejection_language constraint | REVIEW 2.85, rejectionLanguage defaulted to "en" safely (my earlier proactive fix confirmed working) |
| EC-7 Garbage CV | Malformed input | REVIEW 1.8 — no crash, no false high score, correct safe fallback |

### Hard safeguards — explicitly verified, zero violations across all 13 live runs
- **Never auto-reject anyone scored ≥2.5**: all 3 REJECT-tier results scored 1.85–1.95 — confirmed, and structurally impossible to violate by the code's branch order (REJECT is only reachable after the ≥4.0 and ≥2.5 branches both fail).
- **Auto-rejection only with disqualifier_triggered AND low score**: same structural guarantee — confirmed.

### Findings to flag to Firas/Timo (not safeguard violations — rubric/prompt quality)
1. **Laura Meier and Markus Weber both scored SHORTLIST despite the test design intent of "should be penalized/forced to review."** Root cause: the rubric in GC_context.md (skills_match 30%, language_fit 25%, location_fit 20%, seniority_fit 15%, career_stability 10%) has no "industry/domain fit" dimension distinct from skills_match, and the model doesn't strongly penalize seniority *overshoot* the way GC_context's CV-6 narrative implies it should. The system is behaving consistently with the literal rubric given — this is a tension between the documented rubric and the documented test expectations, not a code bug. I did not unilaterally change the weights since they're explicitly specified in GC_context.md; flagging for a product decision.
2. **Disqualifier reasoning text is sometimes a bit off for "wrong field" cases**: both Sophie Dubois and Sophie Bernard (nursing CVs misapplied to PE roles) got disqualifier_reason "lack of European or Asian exposure" instead of the more obviously correct "completely wrong field" (which GC_context.md explicitly lists as a valid disqualifier category). Cosmetic — tier/score were correct either way — but worth tightening the prompt's disqualifier examples if this matters for the rejection email's tone.

### Integration confirmed end-to-end with real data
System 2 picked up every test candidate automatically and synced them to the correct Trello list matching their Stage (REJECT→Rejected list, SHORTLIST/REVIEW→Screening list) — confirmed by direct Trello API check after the test run.

---

## 10. Architecture update (2026-06-25) — Combined ALL-IN-ONE workflow

Per Firas's request, all 6 systems were merged into a single n8n workflow ("ALL-IN-ONE — Gunia Consulting Automation", id `Aah647xxt7JS52s3`, 70 nodes, organized with colored sticky notes per section for readability when shared). **This is now the primary/active workflow.** The 6 separate per-system workflows still exist in n8n but are deactivated — kept for modular debugging, not deleted.

Both architectures cannot run simultaneously: they'd poll/write the same Notion/Trello/Webflow data on overlapping schedules, risking the same duplicate-creation race condition documented in §8. `.env` now documents both sets of webhook URLs and a `WEBHOOK_MODE` flag for reference — switching modes means activating one set and deactivating the other in n8n directly (n8n Cloud doesn't read this `.env` file; it's for human/ops reference only).

Two more fixes made during this merge:
- **Webflow's `cms:write` scope**: the OAuth-based dedicated Webflow node could never get write access (the OAuth app only ever requests read scopes — no amount of reconnecting fixes this). Replaced with a Webflow **Site API Token** (Header Auth) calling the REST API directly via HTTP Request nodes — same pattern already proven for GitHub Models. Also discovered the Webflow site had never been published, which blocks CMS item publishing with a 409 "site not published" error until published once.
- **`executeOnce` placement**: in the SDK, `executeOnce: true` must be inside `config`, not as a sibling key on the `node()` call — got this wrong on the first pass, reproduced the same item-multiplication bug from §8 in the dashboard's Jobs/BD fetch nodes (15→90→720 inflation), caught via the dashboard's own count check, fixed by patching node settings directly.

### Decisions made, not just executed
- **FastAPI + separate database**: recommended against. The current setup (n8n as backend, Notion as database, HTML+Alpine.js as frontend) is already a fully functional app; adding FastAPI would duplicate this stack for no functional gain, contrary to the project's "prefer simple, working" mandate.
- **Visual Webflow job-listing page**: not yet built. Webflow's Designer tools (page/element building) require a live, foregrounded browser connection to the Webflow Designer app — not available over plain REST API like the CMS sync. Waiting on Firas to open the Designer link and keep it active.

---

## 5. What can happen in parallel vs. what's sequential

**Sequential dependency chain (must go in this order):**
1. Notion schema finalized (done) →
2. System 1 core scoring flow (Form → Notion → score → route) →
3. Everything else reads from the same Notion Candidates/Job Requirements schema, so changing the schema after Systems 2/3/dashboard are built means revisiting them.

**Once the schema is locked, these are fully independent and can be built in any order / in parallel:**
- System 1b (dashboard) — only needs read/write access to Candidates DB
- System 2 (Trello sync) — only needs Trello board to exist + Stage field
- System 3 (Webflow sync) — only needs Webflow Jobs collection + Job Requirements DB
- System 4 (BD pipeline) — fully separate data (BD Pipeline DB), no dependency on the others at all — could be built first if you wanted, but it's lowest business priority per GC_context.md

**Recommended order:** System 1 core → (System 1b dashboard + System 2 Trello + System 3 Webflow, any order/parallel) → System 4 last.

---

## 6. Immediate next actions (my side, no further input needed from you)
1. Create Trello "GC Template" board + 6 lists via API
2. Create Webflow "Jobs" CMS collection on the Hiring Agent site via MCP
3. Build System 1 core workflow in n8n
4. Test with the 6 sample CVs from GC_context.md

I'll start on these unless you want to redirect first.
