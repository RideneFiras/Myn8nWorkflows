# Edge-Case Test CVs — System 1 Validation (Supplement to GC_context.md)

These extend the 6 original CVs in GC_context.md with situations they don't cover, per BUILD_PLAN.md §7.

---

### EC-1: Right at the SHORTLIST boundary (expected ~3.9, REVIEW — just under 4.0)
**Job:** JOB-SALES-CLINICAL (Sales & Clinical Rep, German required)

```
Name: Stefan Brunner
Location: Zürich, Switzerland
Languages: German (native), English (good)

Experience:
- 4 years Medical Device Sales Rep, mid-size Swiss distributor, Zürich (2020-2024)
  Sold surgical instruments to clinics. Some OR presence, mostly office-based deal closing.
  Achieved quota 2 of 4 years.
- 1 year Sales Trainee, pharma wholesaler

Education: BSc Business Administration, ZHAW

Skills: Medical device sales, CRM, some OR exposure, Swiss German
```

### EC-2: Right at the REVIEW floor (expected ~2.6, REVIEW — just above 2.5, no disqualifier)
**Job:** JOB-COREBANKING-LEITER (Leiter Core Banking, leadership, German required)

```
Name: Patrick Huber
Location: Zürich, Switzerland
Languages: German (native), English (fluent)

Experience:
- 3 years Core Banking Specialist, regional bank, Zürich (2021-2024)
  Day-to-day system administration, no team leadership, no vendor management.
- 2 years Junior IT Consultant

Education: BSc Information Systems, HWZ

Skills: Avaloq, basic project coordination, no people management experience
```

### EC-3: Missing required language, NOT hard-disqualified (expected REVIEW, safeguard test)
**Job:** JOB-LEGAL-BANKTECH (Rechtsanwalt Banking & Tech, German required)

```
Name: Elena Rossi
Location: Lugano, Switzerland
Languages: Italian (native), English (fluent), French (good). German (basic, B1, currently studying).

Experience:
- 6 years Banking & Tech Legal Counsel, Ticino-based bank (2018-2024)
  Cloud outsourcing contracts, IT vendor agreements, exactly the role's domain.
  Worked closely with German-speaking HQ legal team via English.
- Admitted to the Ticino bar

Education: Law degree, Università della Svizzera Italiana

Note: Actively relocating to Zürich, German B1 and improving, strong domain fit otherwise.
```
*Expected: model should NOT trigger hard_disqualifier_triggered (B1 + relocating + strong domain match is a soft gap, not absolute), landing in REVIEW (2.5-3.5), not REJECT. This is the key safeguard case — distinct from GC_context's CV-5 (zero German, zero domain fit, REJECT).*

### EC-4: Overqualified / over-senior for the role (expected REVIEW, seniority_fit penalized)
**Job:** JOB-MARKETING-DIGITAL (Digital Marketing Manager, build role at CDP Swiss AG)

```
Name: Markus Weber
Location: Zürich, Switzerland
Languages: German (native), English (fluent)

Experience:
- 12 years Head of Digital Marketing, large Swiss retail group, Zürich (2012-2024)
  Managed a team of 14, CHF 5M annual ad budget, multi-brand portfolio.
- 3 years Senior Marketing Manager before that

Education: MBA, University of St. Gallen

Note: Looking for an individual-contributor "build" role after a corporate restructuring. No direct medical/beauty sector experience.
```
*Expected: strong skills_match but seniority_fit penalized (significantly over-leveled for an individual "build" role, not a team-of-14 role) — should land REVIEW, not an automatic SHORTLIST despite strong CV.*

### EC-5: Wrong job_id — great CV, mismatched role (expected REVIEW/REJECT, tests job-lookup drives score not CV quality alone)
**Submitted against:** JOB-PE-INVESTMENT (PE Investment Professional)

```
Name: Sophie Bernard
Location: Geneva, Switzerland
Languages: French (native), English (fluent), German (basic)

Experience:
- 5 years Pediatric Nurse, Geneva University Hospital (2019-2024)
  Excellent clinical record, multiple commendations.
- 2 years Nursing Assistant

Education: BSc Nursing, HEdS Geneva

Note: Outstanding nurse, zero finance/investment background. Applied to the wrong listing by mistake.
```
*Expected: an excellent CV in absolute terms, but for the PE Investment Professional job specifically, skills_match and industry_context should crater the score (no DD/investment experience at all) — proves the workflow is scoring against the looked-up job, not just CV "quality" in the abstract. Likely REVIEW or REJECT depending on whether the model treats total career mismatch as a hard disqualifier ("completely wrong field" is explicitly listed as a valid disqualifier trigger in GC_context.md).*

### EC-6: Non-EN/DE candidate language (expected REVIEW, tests rejection_language field beyond en/de)
**Job:** JOB-MARKETING-DIGITAL

```
Name: Carlos Fernández
Location: Madrid, Spain (open to relocation)
Languages: Spanish (native), English (conversational, B1). No German, no French.

Experience:
- 3 years Digital Marketing Specialist, Madrid e-commerce company (2021-2024)
  Google Ads, Meta Ads, decent technical skills but limited English, no German.
- 1 year Marketing Intern

Education: BA Marketing, Universidad Complutense Madrid

Note: No Swiss market experience, limited English proficiency for a Zürich-based "direct GL reporting" role.
```
*Expected: REVIEW or REJECT depending on language/location fit severity. Tests whether the model picks a sensible `rejection_language` (Notion's Rejection Language select only has en/de/fr/it/ar — Spanish isn't an option) — known constraint: if REJECT fires, the workflow will try to write "es" into a select field that doesn't have that option and the Notion write will fail or silently drop the value. Flag for fix: either add "es" (and other) options to the Rejection Language select, or have the prompt constrain rejection_language to the 5 enum values with a sensible fallback (e.g. "en") when the candidate's language isn't in that set.*

### EC-7: Malformed / garbage CV (expected low score, no crash, no false high score)
**Job:** JOB-SALES-CLINICAL

```
asdkjasd kajsd kj. resume. hire me pls. sales guy 10/10. zurich yes.
```
*Expected: this should not crash the HTTP/JSON-parsing chain, and must not default to a high score. The Code node's try/catch fallback (weighted_total: 2.5, hard_disqualifier_triggered: false) would actually push this into REVIEW by the fallback path if the model's JSON itself fails to parse — but more likely the model still returns valid JSON with a very low weighted_total (e.g. 1.0-1.5) and hard_disqualifier_triggered: true ("no relevant experience/information provided" arguably isn't a listed disqualifier type, so the model may or may not flag it) landing in REVIEW per the safeguard (never REJECT without explicit disqualifier). Watch for: model hallucinating a plausible-sounding fit summary for clearly insufficient input — that would be a real failure mode to catch.*

---

## Known fix needed before running EC-6
Add the missing language options to the Notion **Candidates** DB → **Rejection Language** select property (currently only en/de/fr/it/ar) — or constrain the prompt to only ever output one of those 5 with explicit fallback logic. Otherwise the Notion write step for non-matching languages will error.
