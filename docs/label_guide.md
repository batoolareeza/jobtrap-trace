# JobTrap Trace — Labelling Guide (One-Page Reference)

This guide defines how two labellers independently tag overseas-job and migration ads so we can measure agreement (Cohen's kappa) and build a reliable evaluation set (Report Sections 4.2, 8.3, 8.4, 9).

> **Core rule:** A label records **risk indicators**, never legal guilt. Label what is written in the ad (and OCR text), not guesswork about the poster.

---

## 1. Binary Risk Label (`label`)

| Label | Meaning | Mark this when… |
|---|---|---|
| `1` (High Risk) | Strong indicators of fake recruitment, illegal migration ("dunki"), or deceptive/exploitative recruitment | **2 or more** red flags below appear, **OR** **1 severe indicator** (`done base`/`reach base`, `dunki`/`game`/`hundi`, upfront mobile-wallet fee for an offer letter, or "good looking" young women recruitment without a real company). |
| `0` (Safe / Low Risk) | Appears to be a standard job listing or compliant licensed OEP ad | Clear employer or **active licensed OEP** with realistic requirements (experience, trade test/interview), verifiable corporate contact/office, and **no** deceptive promises or illegal-route terms. |
| `?` (Uncertain) | Too short, unreadable OCR, or genuinely ambiguous | Use sparingly and explain in `notes`. Adjudicate together after computing initial kappa. |

### Red Flags Checklist (Report Section 3.5)
1. **No company identity:** No verifiable company name, physical office address, website, or department.
2. **Phone / WhatsApp only:** Contact is only a mobile number or WhatsApp (no corporate email or site).
3. **Free email:** Uses Gmail, Yahoo, Hotmail, or Live instead of an official domain.
4. **Artificial urgency:** "Urgent departure", "24 ghante mein offer letter", "limited seats" with no real deadline.
5. **High salary, low/no qualification:** Promises high foreign pay (AED/SAR/EUR) with no skill or experience asked.
6. **No screening:** "No interview", "no IELTS", "no experience", "koi test nahi".
7. **Done base / reach base:** Promises a "guaranteed visa" or "pay after visa" without embassy/trade screening.
8. **Dunki / smuggling language:** "Dunki", "the game", "game lagwayen", "hundi/hawala after arrival".
9. **Exploitative women-targeted pitch:** Receptionist, secretary, beautician, or cabin crew asking for "good looking" and young (18–25) female candidates without formal employer details.
10. **Upfront wallet fee / flyer-only number:** Registration or medical fee requested via EasyPaisa/JazzCash, or a flyer image containing only a phone number and destination.

---

## 2. Possible Scheme Type (`scheme`)

Pick the closest primary category (or `none` if `label = 0`):

- `done_base_visa` — Guarantees visa/work permit ("done base", "reach base", "pay after visa", fake-document hints).
- `dunki` — Irregular border crossing / smuggling ("dunki", "game", Europe route via hundi/hawala).
- `women_jobs` — Female-targeted overseas jobs with appearance/age cues ("good looking", age 18–25) and vague employer details.
- `generic_fraud` — Advance fee, 24-hour offer letter, or multiple red flags without a more specific scheme above.
- `none` — Benign local job or compliant licensed OEP ad (`label = 0`).

---

## 3. Edge Cases (How to Stay Consistent)
- **Active BEOE licence in text ≠ automatically safe:** P6 warns some licensed OEPs use unregistered sub-agents. If a licensed ad still uses "done base" or "no interview", mark `1`.
- **Missing licence ≠ automatically risky:** Domestic Pakistani jobs (e.g., local driver in Lahore using Gmail) do not need a BEOE OEP licence; mark `0` unless fraud red flags appear.
- **Safety & Ethics:** Never contact any number, never visit suspicious private groups, never store victim personal records, and drop/report any abusive content immediately.
