# Appels d'Offres Tunis Search

An n8n chat workflow that lets you search Tunisian public tenders (HAICOP — marchespublics.gov.tn) using natural language in French or English.

## What it does

Type something like _"informatique en nabeul"_ or _"travaux PME à Sfax"_ in the chat and get back a structured list of matching tenders with links, deadlines, and buyer info.

## How it works

```
Chat Trigger
    └─► Information Extractor (OpenAI gpt-4o-mini)
            Extracts: keywords, region, procurement method, SME filter, date range
    └─► Build API URL (Code node)
            Maps extracted fields to marchespublics.gov.tn filter codes
            Uses the DataTables JSON endpoint (up to 100 results per call)
    └─► Fetch Tenders (HTTP Request)
            GET https://www.marchespublics.gov.tn/fr/appels-doffres?...
    └─► Format Results (Code node)
            Returns a markdown list with tender ID, buyer, object, deadline, PME flag
```

**Key discovery:** the site uses server-side DataTables — the underlying endpoint returns clean JSON (not HTML), so no scraping needed.

## Files

| File | Description |
|------|-------------|
| `workflow.json` | Import-ready n8n workflow |
| `filters_mapping.json` | Complete mapping of all dropdown codes (1,200 orgs, 24 regions, 5 procedures, 23 financing modes) — extracted via Playwright |
| `filters_raw.json` | Raw dropdown data extracted from the live site |
| `search_parser_prompt.txt` | System prompt used for the Information Extractor node |
| `appel doffre prompt` | Original project brief |

## Setup

1. **Import** `workflow.json` into your n8n instance
2. **Connect** your OpenAI credential to the `OpenAI Chat Model` node
3. **Publish** the workflow
4. Open the chat and search

## Supported filters

| Filter | Examples |
|--------|---------|
| Keywords | informatique, travaux, fournitures, nettoyage |
| Region | Tunis, Nabeul, Sfax, Sousse, Bizerte… (all 24 governorates) |
| Procurement method | appel d'offres ouvert, marché négocié… |
| SME only | "PME", "petite entreprise", "SME" |
| Deadline range | "avant le 1er juin", "this month" |

## Example queries

- `"appels d'offres en informatique à Nabeul"`
- `"travaux réservés aux PME à Sfax"`
- `"fournitures de bureau Tunis appel d'offres ouvert"`
- `"IT tenders in Bizerte closing before June 2026"`
