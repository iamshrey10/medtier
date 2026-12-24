# MedTier product spec

Draft, December 2026. Phone web app only.

## The problem

International students in Tempe get sick and don't know what to do next. Everything about US healthcare is new: urgent care versus the ER, copays, pharmacists, when the campus clinic is open. So people guess. Some go to the ER for something a pharmacist could have handled, and pay the $200 ER copay on the ASU plan. Others wait at home when they really shouldn't. On top of that, the medicines they brought from home have names that US pharmacists often don't recognise.

MedTier is built around one question: where should I go for care right now, and what will it cost?

## Who it's for

The main user is an international student at ASU who is on the ASU student health plan, using their phone, often late in the evening.

Picture Priya, a first-year grad student from India. It's Thursday, 9:40 PM. She's had a sore throat and fever since the morning, and the campus clinic closed hours ago. She wants to know if this can wait, who she can call tonight, and what it's going to cost.

For medicine names, I'm starting with India (around 30 common brands) and adding smaller starter lists for China, Saudi Arabia and Taiwan. The interface is English only for now.

## What it should do

1. Give one clear next step on a five-level ladder: home care, pharmacist, ASU Health Services or its after-hours line, urgent care, emergency room.
2. Keep 911 and 988 one tap away on every screen.
3. Show what each option costs on the ASU plan and whether it's open right now.
4. Translate a medicine name from home into its US name, and say whether it's sold over the counter here.
5. Be upfront about where facts come from. Every phone number, opening time and cost shows its source and the date it was last checked.

## What it won't do

It won't diagnose. MedTier never names a condition or tells you what you "have". It won't give doses or drug advice either; for that it points you to a pharmacist. There are no accounts, no chat history, no booking, no ratings and no notifications. There's no desktop layout, and no languages other than English in this first version.

## How the AI is used

The AI reads your words and turns them into a short list of symptoms, which you confirm. It can ask up to two follow-up questions, and you answer them by tapping.

Everything else is handled by fixed rules that are written and tested ahead of time. Warning-sign rules run before the AI sees your text, so if something serious shows up you see 911, 988 or the ER immediately. Care-level rules then choose your step on the ladder, and the AI can't lower it. If the AI is slow, down, or sends back something that doesn't make sense, the app falls back to the symptom buttons and the rules, and leans toward the higher level of care.

The app says this in plain words on the Care screen and in the Learn tab, and the README explains it too.

## Screens

There are four tabs along the bottom that never go away: Care, Places, Medicines and Learn. In the top right of every screen there are two buttons, "911 Emergency" and "988 Crisis".

### Care

A big text box ("Tell us what is going on, in your own words") and five symptom buttons you can tap to get started. Your insurance shows as a single line, "ASU student plan (UnitedHealthcare)", with a Change link; the choice is remembered on your phone only. Under the main button there's a short note: your text goes to the AI provider, which only reads it, fixed rules choose the level, and nothing is saved. The whole screen fits on a 390 by 800 phone screen without scrolling.

How I'll know it works: typing "chest pain" and pressing Find my care level shows the 911 screen in under a second, and the server log (which never stores text) shows no AI call was made.

### Assistant

This shows what the AI understood, for example "sore throat, fever, started this morning. Is that right?", with Yes and Change buttons. Then it asks at most two warning-sign questions with Yes, No and Not sure. Not sure counts as yes. The screen also says plainly that the assistant doesn't diagnose, give doses or pick the care level.

How I'll know it works: answering Yes to the breathing question leads to the 911 screen, and the decision log shows which rule fired.

### Result

The first thing you see is the answer itself, a line or two on why, the main action (like "Call 480-965-3349") and a second option ("Urgent care nearby"). Scroll down for the full ladder with your step highlighted, a "Why this recommendation?" box, a "Go higher if you have..." list, and the date the facts were checked, with links to the sources.

How I'll know it works: a test case for each of the five levels gives the right headline and action, and every fact on screen has a source and a date.

### Emergency

A full screen with no animation and one big "Call 911" button. For self-harm, it shows "Call or text 988" first, then the ASU crisis line (480-921-1006), then 911. For sepsis and pregnancy warning signs it shows both "Call 911" and "Go to the ER now". For poisoning it shows Poison Help (1-800-222-1222), plus 911 if the person is unconscious or not breathing.

### Places

Filters for Open now, Pharmacy, Urgent care and ASU, and a switch between list and map. Each place shows its name, distance, whether it's open or closed (always with an icon and a word, never colour alone), its hours, when those hours were checked, and Call and Directions buttons. Location is optional and only asked for here. Distances are worked out on the phone, and the server never gets your coordinates.

### Medicines

Pick a country and type the name on the box. The result shows the active ingredient, the US generic name, a common US brand, and whether it's over the counter or prescription-only in the US at that strength. A note explains that the same ingredient doesn't mean the same product or strength is right for you, and that the app never gives doses. "Copy for pharmacist" copies a short summary you can show at the counter.

Only entries that have been checked by hand are shown. There's no AI guessing here. If a name isn't in the list, it says so and suggests asking a pharmacist.

### Learn

Five short cards: ER or urgent care, what a copay is, how to use your ASU plan, pharmacist test-and-treat in Arizona (marked as pending until the Board of Pharmacy protocol is confirmed), and what to bring to a visit. Plus a card on how MedTier itself works.

## How success is measured

| What | Target | How it's checked |
|---|---|---|
| Red-flag recall on the test set | 100%, and any miss blocks a deploy | Eval harness in CI |
| Routing accuracy, over- and under-triage | Reported with confidence intervals; no target until a clinician has reviewed the rules | Eval harness, results saved in `evals/results/` |
| Response time without AI | Under 300 ms at the server (p95) | k6 load test with the AI mocked |
| Response time with AI | Under 2 seconds (p95) | k6 with a mocked AI at real measured latency, plus a small live sample |
| Accessibility | WCAG 2.2 AA basics, zero axe-core violations on the main screens | Playwright with axe, plus a manual keyboard and screen-reader pass |
| Privacy | No symptom text in any log, trace or error report | A canary test in CI |

## Not in the first version

Accounts and saved history, booking, insurance plans beyond a simple "other" or "none", other languages, native apps, anywhere outside Tempe and nearby Phoenix and Mesa, and the machine-learning red-flag classifier, which comes later.

## Risks

The clinical and privacy risks are covered in [SAFETY.md](SAFETY.md). On the product side, the big ones are pharmacy hours going out of date (handled with hand checks and "may be out of date" flags), ASU facts changing every year (each fact stores a date to review it by), and people reading the result as a diagnosis (handled through careful wording, the "Go higher if" list and the 911 button that's always visible).

## Open questions

- Who will review the rules and wording as a clinician (see [NEEDS-A-PERSON.md](NEEDS-A-PERSON.md)).
- Whether ASU is fine with its name appearing in factual text like "ASU Health Services". That's a question for ASU Trademark Licensing, which hasn't been asked yet. No ASU logos or colours are used.
