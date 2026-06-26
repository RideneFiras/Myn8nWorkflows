# Gunia Consulting — Setup & Configuration
## Everything Claude Code Needs to Connect and Run

---

## Step 0 — New Computer Setup (Install These First)

Before anything else, install these on the machine:

```bash
# Node.js (required for n8n MCP and Playwright MCP)
# Download from https://nodejs.org — install LTS version

# Claude Code CLI
npm install -g @anthropic-ai/claude-code

# Playwright MCP server
npm install -g @playwright/mcp

# Install Playwright browsers
npx playwright install chromium

# Python (for any helper scripts)
# Download from https://python.org if not installed

# Verify installs
node --version
claude --version
npx playwright --version
```

---

## Step 1 — Accounts to Create (Do This Before Running Claude Code)

Create accounts on each of these. Free plans are enough.

| Service | URL | What to get |
|---|---|---|
| **Manatal** | manatal.com | 14-day free trial, no card. Get API token from Admin → Features → Open API |
| **Notion** | notion.so | Free plan. Create a new integration at notion.so/my-integrations |
| **Trello** | trello.com | Free plan. Get API key + token from trello.com/app-key |
| **Webflow** | webflow.com | Free plan. Get site API token from Site Settings → Integrations |
| **Telegram** | telegram.org | Message @BotFather → /newbot → copy the bot token. Also get your own chat ID via @userinfobot |
| **GitHub** | github.com | Already have account. Go to Settings → Developer Settings → Personal Access Tokens → Fine-grained → create with `models:read` scope |
| **n8n Cloud** | n8n.io/cloud | Already have account. Get the n8n MCP connection details |

---

## Step 2 — The .env File

Create a file called `.env` in your project root. Fill in every value before starting Claude Code.

```env
# ─── LLM (GitHub Models — Free) ───────────────────────────────────────────────
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GITHUB_MODELS_BASE_URL=https://models.github.ai/inference
GITHUB_MODELS_MODEL=openai/gpt-4o-mini

# ─── Manatal ATS ──────────────────────────────────────────────────────────────
MANATAL_API_TOKEN=your_manatal_api_token_here
MANATAL_BASE_URL=https://api.manatal.com/open/v3
# Your Manatal subdomain (e.g. if your login is acme.manatal.com → MANATAL_SUBDOMAIN=acme)
MANATAL_SUBDOMAIN=your_subdomain_here

# ─── Notion ───────────────────────────────────────────────────────────────────
NOTION_API_TOKEN=secret_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
# Create two databases in Notion and paste their IDs here
# Database ID is in the URL: notion.so/{workspace}/{DATABASE_ID}?v=...
NOTION_JOB_REQUIREMENTS_DB_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
NOTION_BD_PIPELINE_DB_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# ─── Trello ───────────────────────────────────────────────────────────────────
TRELLO_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TRELLO_API_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
# ID of the Trello board to use as template for new job boards
TRELLO_TEMPLATE_BOARD_ID=xxxxxxxxxxxx
# ID of the "Past Jobs" folder/workspace to archive closed boards into
TRELLO_ARCHIVE_LIST_ID=xxxxxxxxxxxx

# ─── Webflow ──────────────────────────────────────────────────────────────────
WEBFLOW_API_TOKEN=your_webflow_site_api_token_here
WEBFLOW_SITE_ID=your_webflow_site_id_here
# ID of the CMS collection that holds job listings
WEBFLOW_JOBS_COLLECTION_ID=your_collection_id_here

# ─── Telegram ─────────────────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN=0000000000:xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
# Timo's personal Telegram chat ID (get from @userinfobot)
TELEGRAM_TIMO_CHAT_ID=000000000

# ─── Gmail (for auto-rejection emails) ────────────────────────────────────────
# Connected via n8n OAuth node — no token needed here
# Just make sure the Gmail account is authenticated in n8n before running
GMAIL_SENDER=growth@guniaconsulting.com

# ─── n8n Cloud ────────────────────────────────────────────────────────────────
N8N_BASE_URL=https://your-instance.app.n8n.cloud
N8N_API_KEY=your_n8n_api_key_here
# Your n8n instance URL for Playwright to open
N8N_PLAYWRIGHT_URL=https://your-instance.app.n8n.cloud

# ─── Notion Webhook (n8n webhook URL for BD pipeline) ─────────────────────────
# These get filled in after you create the n8n webhooks
N8N_WEBHOOK_NEW_CANDIDATE=https://your-instance.app.n8n.cloud/webhook/new-candidate
N8N_WEBHOOK_NEW_JOB=https://your-instance.app.n8n.cloud/webhook/new-job
N8N_WEBHOOK_JOB_UPDATED=https://your-instance.app.n8n.cloud/webhook/job-updated
N8N_WEBHOOK_STAGE_CHANGED=https://your-instance.app.n8n.cloud/webhook/stage-changed
```

---

## Step 3 — MCP Configuration for Claude Code

Create or update your Claude Code MCP config file at `~/.claude/mcp_settings.json` (or wherever your Claude Code config lives):

```json
{
  "mcpServers": {
    "n8n": {
      "type": "http",
      "url": "${N8N_BASE_URL}/mcp",
      "headers": {
        "X-N8N-API-KEY": "${N8N_API_KEY}"
      }
    },
    "playwright": {
      "command": "npx",
      "args": ["@playwright/mcp", "--browser", "chromium"],
      "env": {}
    }
  }
}
```

**After setting this up, Claude Code has:**
- `n8n MCP` → can create, read, update, and trigger n8n workflows directly
- `playwright MCP` → can open a browser, navigate to n8n Cloud UI, fill forms, click buttons — full visual automation fallback

---

## Step 4 — Notion Setup (Manual, Takes 5 Minutes)

1. Go to notion.so and create a new page called "GC Automation"
2. Inside it, create two databases:

**Database 1: "Job Requirements"**
Add these properties:
- `Manatal Job ID` — Title type
- `Job Title` — Text
- `Requirements JSON` — Text (this holds the full extracted JSON)
- `Last Updated` — Date

**Database 2: "BD Pipeline"**
Add these properties:
- `Company` — Title type
- `Signal` — Text
- `Warmth` — Select (options: Warm, Cold)
- `Suggested Action` — Text
- `Week` — Date
- `Status` — Select (options: New, Contacted, Pass)

3. Go to notion.so/my-integrations → create a new integration called "GC Automation"
4. Copy the integration token → put in `.env` as `NOTION_API_TOKEN`
5. Open each database → click ··· menu → Connections → connect your integration
6. Copy each database ID from the URL → put in `.env`

---

## Step 5 — Manatal Webhook Setup

Once you have your Manatal trial account:

1. Log in as admin
2. Go to Administration → Open API → Generate Token → copy to `.env`
3. Go to Administration → Open API → Webhooks
4. Add webhooks pointing to your n8n webhook URLs:
   - `candidate.created` → `N8N_WEBHOOK_NEW_CANDIDATE`
   - `job.created` → `N8N_WEBHOOK_NEW_JOB`
   - `job.updated` → `N8N_WEBHOOK_JOB_UPDATED`
   - `candidate.stage_changed` → `N8N_WEBHOOK_STAGE_CHANGED`

Note: n8n webhook URLs are only available after you create the workflows. Create workflows first in n8n, get the URLs, then come back and register them in Manatal.

---

## Step 6 — Trello Setup

1. Go to trello.com/app-key
2. Copy the API Key → `TRELLO_API_KEY`
3. Click "Generate a Token" on that page → copy → `TRELLO_API_TOKEN`
4. Create a Trello board called "GC Template" with these lists:
   - `Applied`
   - `Screening`
   - `Interview`
   - `Offer`
   - `Placed`
   - `Rejected`
5. Copy the board ID from the URL (the part after trello.com/b/) → `TRELLO_TEMPLATE_BOARD_ID`
6. Create a list called "Past Jobs" on any board → copy its ID → `TRELLO_ARCHIVE_LIST_ID`

---

## Step 7 — Webflow Setup

1. Log in to Webflow
2. Go to the guniaconsulting.com site (or create a test site)
3. Create a CMS Collection called "Jobs" with these fields:
   - `title` (built-in)
   - `location` — Plain text
   - `client` — Plain text
   - `engagement-type` — Plain text
   - `description` — Rich text
   - `apply-url` — Link
   - `language` — Option (EN, DE)
   - `status` — Option (Open, Closed)
4. Go to Site Settings → Integrations → API Access → Generate API Token → `WEBFLOW_API_TOKEN`
5. Site ID is in the URL when you're in the Webflow dashboard → `WEBFLOW_SITE_ID`
6. Collection ID: call `GET https://api.webflow.com/v2/sites/{site_id}/collections` with your token → copy the jobs collection ID → `WEBFLOW_JOBS_COLLECTION_ID`

---

## Step 8 — GitHub Models API

1. Go to github.com → Settings → Developer Settings → Personal Access Tokens → Fine-grained tokens
2. Create new token, name it "GC Automation LLM"
3. Set expiration (90 days is fine for demo)
4. Under Permissions → select `models: read`
5. Generate → copy → `GITHUB_TOKEN`

Test it works:
```bash
curl -X POST https://models.github.ai/inference/chat/completions \
  -H "Authorization: Bearer $GITHUB_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"model":"openai/gpt-4o-mini","messages":[{"role":"user","content":"say hello"}]}'
```

---

## What Claude Code Can Do Once This Is Set Up

With n8n MCP + Playwright MCP active, Claude Code can:

- **Create n8n workflows** via MCP without opening a browser
- **Open n8n Cloud in Playwright** to visually build or verify workflows
- **Trigger test runs** of workflows via n8n API
- **Check execution logs** to debug failures
- **Update workflow nodes** programmatically
- **Call Manatal, Notion, Trello, Webflow APIs** directly to test integrations
- **Run the full System 1 test** with the 6 test CVs from the context doc

Everything is autonomous. Once Claude Code has the `.env` loaded and MCP servers running, it can build and test the entire automation without manual intervention.

---

## Fallback: If Manatal API Is Restricted on Trial

If the Manatal trial plan blocks API access, Claude Code will use Playwright to:
- Log into Manatal UI with credentials
- Navigate to candidate records and read/write data through the UI
- Register webhooks through the admin panel UI

Manatal credentials for Playwright (add to .env if needed):
```env
MANATAL_LOGIN_EMAIL=your_email@here.com
MANATAL_LOGIN_PASSWORD=your_password_here
```

---

## Checklist Before Telling Claude Code to Start

- [ ] Node.js installed
- [ ] Claude Code CLI installed
- [ ] Playwright MCP installed + chromium downloaded
- [ ] `.env` file created and all values filled in
- [ ] Notion databases created and integration connected
- [ ] Trello template board created
- [ ] Webflow CMS collection created
- [ ] Telegram bot created and chat ID noted
- [ ] GitHub PAT with models:read generated and tested
- [ ] Manatal trial account created and API token generated
- [ ] Manatal admin → webhooks section found (URLs to fill after n8n setup)
- [ ] n8n Cloud account accessible, API key generated
- [ ] MCP config file created at `~/.claude/mcp_settings.json`