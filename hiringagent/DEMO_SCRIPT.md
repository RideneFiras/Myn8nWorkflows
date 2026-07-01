# Demo Script — Gunia Consulting Automation

**Format:** Screen recording, no voiceover needed. Keep under 3 minutes. Move fast. Don't explain everything — let him ask.

---

## The Arc

Show the machine working. Don't explain how it works. Three moments of "wait, that just happened automatically?" is the whole goal.

---

## Scene 1 — The Apply Form (20 sec)

Open the form URL in a browser. Let it load. Don't linger.

```
https://n8n.calmplant-7938ba96.switzerlandnorth.azurecontainerapps.io/form/bf772d9d-d600-4767-a339-e2b502fda87e
```

Show:
- Clean form. Name, Email, Job dropdown, CV text.
- Job dropdown — show the real open roles listed.
- That's it. Move on.

---

## Scene 2 — The SHORTLIST Hit (60 sec) ← the money shot

**What to do:** Submit a strong candidate. Then switch immediately to your phone and wait for the Telegram ping.

**Candidate data to use:**

```
Name:   Thomas Bachmann
Email:  thomas.bachmann@demo.com
Job:    Sales & Clinical Rep (JOB-SALES-CLINICAL)

CV Text:
Name: Thomas Bachmann
Location: Zürich, Switzerland
Languages: German (native), English (fluent)

Experience:
- 6 years Medical Device Sales Representative, Johnson & Johnson MedTech, Zürich (2018–2024)
  Orthopedic implant sales across Deutschschweiz hospital network
  OR presence with surgeons at major Swiss university hospitals
  115% quota attainment, 3 consecutive years
- 2 years Clinical Specialist, Stryker AG, Bern (2016–2018)
  Knee and hip replacement surgical support

Education: BSc Biomedical Science, ETH Zürich

Skills: Swiss German, surgical suite presence, KOL relationships, Deutschschweiz territory
```

**What happens:**
- Form submits
- ~8 seconds later → Telegram message arrives on your phone

**What to show on screen:**
1. Submit the form
2. Cut immediately to your phone (or split screen)
3. Telegram ping arrives: "SHORTLIST: Thomas Bachmann — JOB-SALES-CLINICAL — score 4.7X"
4. Linger 3 seconds. That's the moment.

---

## Scene 3 — The Auto-Reject (40 sec)

**What to do:** Submit a candidate with a hard disqualifier. Then show the rejection email that was automatically sent — in German.

**Candidate data to use:**

```
Name:   Marco Gentile
Email:  [USE YOUR OWN EMAIL so you can show the inbox]
Job:    Rechtsanwalt Banking & Tech (JOB-LEGAL-BANKTECH)

CV Text:
Name: Marco Gentile
Location: Milan, Italy
Languages: Italian (native), English (fluent). No German.

Experience:
- 5 years Corporate Lawyer, Studio Legale Gentile, Milan
  M&A advisory and corporate restructuring
  Italian banking regulation
- 2 years Legal Counsel, UniCredit Italy

Education: LLM Commercial Law, Università Bocconi

Note: Open to relocating to Switzerland.
```

**What happens:**
- No German for a German-required role → REJECT
- Rejection email auto-sent to the email address you submitted

**What to show:**
1. Submit the form
2. Open your email inbox (~10 seconds later)
3. Show the rejection email — professional, in English (or German if the LLM detects German role)
4. Don't read it out loud. Just show it arrived. Move on.

---

## Scene 4 — Trello Updated Itself (25 sec)

Open the Trello board. Don't say anything. Just scroll.

```
Board: GC Template
https://trello.com/b/6a3c57d344d9aac687bdf506
```

**What to show:**
- Thomas Bachmann card in the Screening list (SHORTLIST → Screening stage)
- Marco Gentile card in the Rejected list
- Cards appeared automatically, nobody touched Trello

One slow scroll across the board. That's it.

---

## Scene 5 — The Admin Dashboard (20 sec)

Open the dashboard. Don't explain it.

```
https://n8n.calmplant-7938ba96.switzerlandnorth.azurecontainerapps.io/webhook/dashboard
```

**What to show:**
- Candidates tab: Thomas with score ~4.7, tier SHORTLIST; Marco with score ~1.8, tier REJECT
- The Stage dropdown — hover over it briefly to hint it's interactive
- Switch to the Jobs tab for 2 seconds
- Close it. Don't explain.

---

## Scene 6 — BD Pipeline (15 sec)

Open Notion BD Pipeline database. Quick scroll.

**What to show:**
- Real companies that came in from the last weekly scan
- Warm/Cold classification, signal, suggested action
- Don't read anything. Just show rows exist.

---

## What NOT to show

- The n8n canvas (too technical, kills the mystery)
- Any error states or loading spinners
- The scoring breakdown in detail
- How anything is built

---

## Suggested Edit Flow

```
[Form loads] → [Submit Thomas] → [Phone: Telegram ping] →
[Submit Marco] → [Inbox: rejection email] →
[Trello board: both cards in right lists] →
[Dashboard: scores visible] →
[Notion BD: companies] →
[End — no outro]
```

Cut fast between scenes. Dead air kills demo videos.

---

## What This Leaves Open (Intentionally)

Things you didn't show that he'll ask about:
- How scoring dimensions are defined (answer: he defines them, you tune the prompts)
- Whether this works with Manatal (answer: yes, we swap Notion for Manatal once API access is live)
- Whether the Webflow job board is connected (answer: data layer is done, visual page is one conversation away)
- Salary as a scoring dimension (not in our rubric yet — easy to add)
- LinkedIn warmth matching for BD (next sprint)

These are conversation starters, not weaknesses. Don't volunteer them.
