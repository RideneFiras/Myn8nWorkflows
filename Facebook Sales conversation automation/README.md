# Facebook Sales Conversation Automation

Automatically captures Facebook Messenger leads and writes them to a Google Sheet — no manual copy-pasting. Built for **Archipel Mix** (Moroccan tutoring company, archipelmix.com) but reusable for any Messenger-based sales flow.

## What it does

Every time a prospect sends a message on Messenger, this workflow:

1. **Receives the webhook** from Meta (POST to `/webhook/meta-messenger`)
2. **Fetches the sender's profile** (first name, last name) via Graph API
3. **Checks if the PSID already exists** in the Google Sheet (returning lead vs. new lead)
4. **Fetches the last 2 messages** for conversation context
5. **Runs GPT-4.1-mini** to extract 6 structured fields from the message (handles French, Arabic script, and Darija)
6. **Merges** new data with existing row data (never overwrites manually-entered info)
7. **Upserts the row** in Google Sheets keyed by PSID — one row per lead, forever
8. **Computes Statut** automatically: `ready` when all 5 required fields are filled, `incomplet` otherwise

## Fields extracted by LLM

| Field | Description |
|---|---|
| `prenom` | First name of the **sender** (not the child) |
| `nom` | Last name of the sender |
| `telephone` | Phone number, **preserved exactly as typed** (no normalization) |
| `niveau_scolaire` | Student's school level (e.g. "1ère bac", "3ème collège") |
| `modalite` | `online` / `presentiel` / `les deux` |
| `notes` | Free-form context. Child names go here as `Enfant: <name>` |

## Google Sheet structure

| Column | Description | Auto/Manual |
|---|---|---|
| Date premier contact | First message timestamp | Auto |
| Date dernier message | Latest message timestamp | Auto |
| Prénom / Nom | Sender's name | Auto (LLM + FB profile) |
| Téléphone | Raw phone as typed | Auto (LLM) |
| Niveau scolaire | School level | Auto (LLM) |
| Modalité | Online/Présentiel | Auto (LLM) |
| Campagne | m.me ?ref tag or "organic" | Auto |
| **Statut** | `ready` / `incomplet` — dropdown, auto-computed | Auto (overridable) |
| Notes | Context, child names, observations | Auto (LLM) |
| Lien Messenger | Business inbox link | Auto |
| **Suivi commercial** | `qualifié` / `perdu` — set by sales after call | Manual |
| PSID | Facebook Page-Scoped ID (hidden column) | Auto |

**Color coding:**
- Yellow → Statut = `ready` (all required info collected, needs a sales call)
- Green → Suivi commercial = `qualifié` (converted)
- Red → Suivi commercial = `perdu` (lost)

## Setup

### Prerequisites
- n8n Cloud instance
- Facebook App with `pages_messaging` permission (Standard Access for dev, Advanced Access for production)
- Facebook Page with a long-lived Page Access Token
- Google Sheet set up from `Archipel_Leads.xlsx` (import via File → Import → Replace current sheet)
- OpenAI API key

### Credentials to configure in n8n
| Credential name | Type | Value |
|---|---|---|
| `Meta Page Token` | HTTP Header Auth | `Authorization: Bearer <your_page_token>` |
| `Google Sheets — Archipel` | Google Sheets OAuth2 | Connect your Google account |
| `OpenAI` | OpenAI API | Your OpenAI API key |

### Placeholders to replace in `workflow.json`
- `<YOUR_GOOGLE_SHEET_ID>` — Google Sheet ID from the URL
- `<YOUR_PAGE_ID>` — Facebook Page ID (found in Meta Business Suite or Token Debugger)

### Facebook webhook setup
- **Callback URL:** `https://<your-n8n-instance>/webhook/meta-messenger`
- **Verify token:** `archipel_verify_2026` (or change to match your workflow)
- **Subscribed fields:** `messages`, `messaging_referrals`

### Importing the workflow
1. In n8n: **Workflows → Import from file** → select `workflow.json`
2. Re-attach all 4 credentials (see table above)
3. Activate the workflow

## Files

| File | Description |
|---|---|
| `workflow.json` | n8n workflow (tokens/IDs scrubbed) |
| `Archipel_Leads.xlsx` | Google Sheet template — import to set up headers, dropdowns, and conditional formatting |

## Architecture

```
Messenger DM
    ↓
Webhook (POST /webhook/meta-messenger)
    ↓
Extract payload (PSID, text, ref, echo flag)
    ↓
Filter: text only, no echoes
    ↓
[Fetch FB Profile]  →  first_name, last_name
    ↓
Lookup PSID in Sheet  →  existing row data
    ↓
Fetch last 2 messages  →  conversation context
    ↓
LLM (gpt-4.1-mini)  →  6 structured fields
    ↓
Merge: LLM + FB profile + existing row
    ↓
Compute Statut (ready/incomplet)
    ↓
Upsert Sheet (match by PSID)
    ↓
Respond 200 OK
```

## Known limitations (v1)
- Requires Facebook App Review (Advanced Access) for production use beyond Admins/Testers
- Attachment-only messages are ignored (text required)
- LLM output parser has ~5% failure rate on freeform messages — workflow errors on those runs (no data lost, next message retries)
