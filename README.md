# n8n workflows

The n8n workflows behind my automation work, exported as JSON with their setup notes.

| Workflow | What it does | Connects |
|---|---|---|
| [Hiring agent](hiringagent/) | Takes applications in, scores CVs against the job requirements, alerts the recruiter, and keeps the board and public job page in sync | Notion, Trello, Webflow, Telegram, Gmail |
| [Messenger lead capture](Facebook%20Sales%20conversation%20automation/) | Reads incoming Messenger messages in French, Arabic and Darija, extracts the lead's details and keeps one row per lead | Meta webhooks, OpenAI, Google Sheets |
| [Face-recognition attendance](facereco/) | Clocks employees in and out from a webcam, and sends an alert for unknown faces | FastAPI, Odoo, Telegram |
| [Public tender search](offre%20d'appel/) | Searches Tunisian public tenders from a plain-language question | OpenAI, marchespublics.gov.tn |

## Use one

1. Open the workflow's folder and read its README.
2. In n8n, choose **Import from File** and select the workflow JSON.
3. Create your own credentials for each service. None are included.
4. Test it with sample data before switching it on.

Built by [Firas Ridene](https://firasridene.tech), AI engineer in Tunis.
