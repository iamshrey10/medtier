# Things that need a person

Some parts of MedTier can't be done by code alone. These requests are slow, and a few of them block features, so they're worth starting early.

Last updated: 2026-12-23

| # | Who | What to ask for | Blocks | Needed by |
|---|---|---|---|---|
| 1 | **A clinician** (nurse, physician, pharmacist, or a qualified health faculty member) | Review the red-flag rule list (the draft rules in `docs/SAFETY.md`), the care-level rules, the disclaimer text, and the "call 911 / go to the ER" wording for sepsis and maternal signs. Sign off in `docs/SAFETY.md` | A public launch. Also the biggest factor for any paper | Before sharing the link publicly (Week 4). Ask now |
| 2 | **ASU faculty advisor** | Advise the project. Be PI if any study is run. Endorse a first arXiv submission (needed for new submitters). Help find a clinician | Paper, any user study | Optional. Ask now if a paper is still wanted |
| 3 | **ASU IRB** | Ask for a "not human subjects research" determination for (a) the vignette-only evaluation and (b) usability testing with students. Only the IRB can decide this, and students can't be PI | Testing with real students, any paper using human input | Before any student testing (after Week 4) |
| 4 | **ASU Trademark Licensing** | Written permission to use ASU's name or marks, or confirm the app should say only plain text like "ASU Health Services" (not a logo) | Naming and branding, public launch | Before launch |
| 5 | **ASU Health Services** (and ISSC) | Confirm: hours and holiday closures, who answers 480-965-3349 after hours, whether HealthiestYou 24/7 telehealth is included for the ASU plan, and that the app may describe their services | Accuracy of the clinic card | Week 2-3 |
| 6 | **Project owner, in a browser** | Check the Board of Pharmacy site (pharmacy.az.gov) for the approved test-and-treat protocol, or phone the Board. The research could not read it | Feature B wording ("pending" vs "available") | Week 3 |
| 7 | **2-4 people who write test messages** | Write 100+ symptom messages in their own words, including Indian English and Hinglish, with the expected care level, in a file never used for training or rule-writing. They should not see the rules | The red-flag classifier test set. Also strengthens the safety eval | Week 3 (eval set), before any classifier work |
| 8 | **A native or fluent reader per country** | Check brand names in native scripts and the starter medicine lists for China, Saudi Arabia and Taiwan | Medicine translator quality | Week 4 |
| 9 | **Project owner** | Create and own: GitHub repo, AWS account (with a $1 budget alert), Vercel, Neon and Upstash accounts, and the OpenAI account with billing and a spending limit | Deploy, AI intake | Week 1 (deploy), Week 3 (LLM) |
| 10 | **A lawyer or ASU General Counsel (optional)** | Review the FDA enforcement-discretion stance and the privacy notice | Public launch if the owner wants certainty | Before launch |

Items 1, 4 and 5 are the ones that could hold up a public launch. The app can still be built and shown in a private demo without them. Each request should be short: what's needed, what it'll be used for, and by when.
