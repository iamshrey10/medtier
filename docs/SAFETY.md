# MedTier safety

**This is a draft and no clinician has reviewed it yet.** MedTier shouldn't be used by students until that review (see "Clinician review" below) is done.

## Safety principles

A few ideas shape every safety decision in MedTier.

The rules come before the AI. Red-flag rules read the raw text before any AI call, and read the structured symptoms again afterwards. The AI's only job is pulling out symptoms. It never picks the care level, and it can't lower one.

When in doubt, go higher. Vague wording, partial matches, "Not sure" answers and unclear negation all push toward the more urgent option. Sending someone to a higher level of care than they needed is a cost I'm willing to accept; the opposite isn't.

No diagnoses and no doses. MedTier never names a condition, never gives a dose, and never shows drug facts that didn't come from the hand-checked table.

Getting emergency help never depends on the server. The 911 and 988 buttons are plain phone links on every screen, and they work offline.

And every fact on screen shows where it came from and when it was checked.

## Actions

| Code | Meaning | What the user sees |
|---|---|---|
| `911` | Call 911 now | Emergency screen, "Call 911" first |
| `911_ER` | Call 911 or go to the ER now | Both buttons, for areas where sources say "immediately" but not "call 911" |
| `ER` | Go to the emergency room now | ER directions and "Call 911 if it gets worse" |
| `988` | Call or text 988 | 988 first, then ASU crisis line 480-921-1006, then 911 |
| `POISON` | Poison Help | 1-800-222-1222, and 911 if unconscious or not breathing |

If several rules fire, the most urgent action wins (`911` > `911_ER` > `ER`). `988` and `POISON` are shown together with any other action that fires.

## Red-flag rules (draft)

Every rule has test cases that should fire, negated cases that shouldn't, and reworded or non-native versions. I checked the sources on 2026-12-17; the full list is at the end.

| id | Trigger (plain words) | Action | Source |
|---|---|---|---|
| RF-01 | Sudden face droop, arm weakness or drift, or slurred or strange speech | 911 | [1] [2] |
| RF-02 | Sudden loss of balance or vision change, with any other stroke sign | 911 | [1] |
| RF-03 | Sudden severe headache with no known cause | 911 | [1] |
| RF-04 | Chest pain, pressure or discomfort lasting 2 minutes or more, or coming and going | 911 | [3] [9] |
| RF-05 | Chest discomfort plus arm, jaw, back or neck pain, sweating, nausea or breathlessness | 911 | [3] [4] |
| RF-06 | Difficulty breathing, blue lips, cannot speak in full sentences, gurgling | 911 | [6] [9] |
| RF-07 | Swelling of face, lips or tongue, throat tightness, or hives with breathing trouble or fainting | 911 | [7] [8] |
| RF-08 | Choking | 911 | [9] |
| RF-09 | Bleeding that will not stop | 911 | [9] |
| RF-10 | Car crash, burns or smoke inhalation, near drowning, deep or large wound | 911 | [9] |
| RF-11 | Head injury plus seizure, repeated vomiting, worsening headache, confusion, cannot wake, or unequal pupils | 911 | [12] |
| RF-12 | Fainting or loss of consciousness | 911 | [9] |
| RF-13 | Sudden confusion or change in mental state | 911 | [9] |
| RF-14 | Thoughts of suicide or self-harm, a plan, or saying goodbye | 988 (911 if acted on or in danger now) | [13] [14] [15] |
| RF-14A | Self-harm already acted on or about to happen: took many pills, attempted, a plan for tonight | 911 and 988 | [13] [14] [15] |
| RF-15 | Wants to hurt someone else | 911 | [9] |
| RF-16 | Coughing or vomiting blood | 911_ER | [9] |
| RF-17 | Swallowed poison, chemicals or too much medicine | POISON | [22] [9] |
| RF-18 | Fever with stiff neck, light sensitivity or confusion | ER | [18] |
| RF-19 | Rash that does not fade when pressed, with fever or feeling unwell | 911_ER | [17] |
| RF-20 | Signs of infection plus confusion, fast breathing, clammy skin or weak pulse (possible sepsis) | 911_ER | [16] [17] |
| RF-21 | Severe abdominal pain | ER | [9] |
| RF-22 | Severe dehydration: no urine or very dark urine, confusion, fainting, fever over 102°F | 911 | [19] |
| RF-23 | Diabetes plus fruity breath, vomiting that won't stop, blood sugar 300 or above, or trouble breathing | ER | [20] |
| RF-24 | Diabetes plus confusion or seizure (possible low blood sugar) | 911 | [21] |
| RF-25 | Pregnant or within 1 year after giving birth, plus any CDC Hear Her warning sign | 911_ER (988 or 911 for thoughts of self-harm) | [23] |
| RF-26 | Seizure without a known epilepsy plan | 911 | [9] [12] |
| RF-27 | Sudden, severe pain anywhere | ER | [9] |

For a few areas the sources don't say what to do, so I had to choose. For sepsis (RF-20) and pregnancy warning signs (RF-25), CDC says to get care "immediately" but doesn't say "call 911", so MedTier shows both "Call 911" and "Go to the ER now". For low blood sugar (RF-24) it shows 911 when there's confusion or a seizure. A clinician needs to sign off on all three.

Some well-known triage tools are off limits because they're copyrighted with no open licence: ESI, the Schmitt-Thompson protocols and the C-SSRS. MedTier links to public warning-sign pages instead.

## Matching rules

"No chest pain" doesn't fire RF-04, but "not sure if it's chest pain" does, because unclear negation counts as present. A negation word only reaches about six words back, stops at a comma or full stop, and stops at "and", "with" or "but". So "no fever and chest pain" still fires. Hindi "nahi" after a symptom ("seene mein dard nahi hai") negates it within the same sentence.

The self-harm rules (RF-14 and RF-14A) ignore negation entirely. Showing the 988 option to someone who wrote "I'm not suicidal" does no harm, and missing it could.

For now, chest pain (RF-04) fires on any mention without checking whether it lasted two minutes. That over-triages on purpose.

The phrase lists include Indian English and Hinglish, like "chest is paining", "saans nahi aa rahi" (can't breathe) and "marna chahta hoon" (I want to die). A native speaker should review each list before real use.

Text over 1,000 characters is turned away with a message instead of being cut, since cutting could drop a warning sign. And a "Not sure" answer to a follow-up question counts as yes.

## Care-level rules (when no red flag fires)

These rules look at the confirmed symptoms, when they started, the follow-up answers, the local day and time, and the insurance.

| Level | Typical case | Example action |
|---|---|---|
| Urgent care | Needs a visit today and ASU Health Services is closed, or symptoms got worse | "Urgent care nearby", about $25 copay |
| ASU Health Services | Needs a visit, the clinic is open (Mon to Fri, 8 AM to 5 PM) | "Call 480-965-3349", $15 visit |
| ASU after-hours line | Needs advice, the clinic is closed, it can wait | "Call 480-965-3349 tonight" |
| Pharmacist | Mild symptoms where over-the-counter advice fits | "Find a pharmacy open now" |
| Home care | Mild symptoms that usually get better on their own | Self-care steps from public sources, plus "Go higher if" |

The ASU plan's own rule is built in: during clinic hours, ASU Health Services has to be the first stop, except for emergencies, urgent care and after-hours visits.

The exact cut-offs for each level (how long, how high a fever, which symptoms) will be set with the clinician and locked before any test cases are written. Every result also shows a "Go higher if you have..." list.

Until then the code uses this draft (v0, in `apps/api/app/domain/care/rules.py`). It works in two steps. The symptoms decide how much care is needed, then the clinic hours decide the step:

| Need | When (draft) | Clinic taking appointments | Clinic closed |
|---|---|---|---|
| Self-care | Cough or headache alone, short and mild | Home care | Home care |
| Over the counter | Fever, sore throat or stomach pain alone, short and mild | Pharmacist | Pharmacist |
| Visit, can wait | Fever with sore throat, fever for 3+ days, stomach pain for 2+ days, anything for 7+ days, or no symptom tapped | ASU Health Services | ASU after-hours line |
| Visit today | Getting worse | ASU Health Services | Urgent care |

"Taking appointments" means Monday to Friday from 8 AM until 30 minutes before the 5 PM close, Arizona time, from the hours in `data/seed/care_facts.json`. ASU doesn't publish holiday closures, so on a holiday the app can wrongly say the clinic is open. Adding a symptom, a longer duration or "getting worse" can only keep or raise the need, and a test checks every combination.

## AI limits

The AI can only answer in one fixed JSON shape: symptoms, when they started, what the person said they don't have, and up to two follow-up questions picked from an approved list. Anything else fails validation. If that happens, the app retries once and then falls back to the symptom buttons and the rules.

The prompt and the validator both rule out doses, drug facts, phone numbers and diagnoses, and there are tests for this, including attempts to sneak instructions in through the symptom text. The AI never sees a location, and it isn't called at all once the red-flag check has found an emergency.

## How accuracy is measured

The rules and cut-offs get locked and tagged in git before a single test case is written, so the tests can't be quietly shaped to fit the rules.

For red-flag recall, each rule gets at least three cases that should fire, one negated case and one reworded or non-native case. The target is 100%, and a single miss blocks a deploy in CI.

Routing accuracy is measured on cases labelled with the four levels used by Levine (2024) and Hill (2020). Over-triage and under-triage are reported separately, with 95% confidence intervals.

As an outside check, I'll run the 15 "emergent" vignettes from Semigran (2015), which are licensed for non-commercial use. There's also a held-out set written by other people that I never look at while building the rules or prompts.

Every run is saved in `evals/results/` with the git commit, model name and date, and any number quoted in the README comes from those files.

## Clinician review

Not done yet. Before any student uses the app, a clinician needs to review every red-flag rule and its action, the care-level cut-offs, and all the wording people see. Their sign-off will be recorded here with their name, role, the date and the git tag they reviewed.

## Privacy and legal stance

MedTier is software that suggests where to get care. FDA guidance says software like this may count as a medical device that the FDA chooses not to enforce against (enforcement discretion). MedTier stays within that: no diagnosis, clear disclaimers, and a clinician review before anyone uses it.

HIPAA doesn't cover a consumer app like this, but the FTC Health Breach Notification Rule and some state health-data laws might. That's a big part of why nothing is stored and there are no trackers.

Before the first submit, the app shows this notice (draft wording):

> **What is and isn't stored.** Your symptom text is used to give you a result. We don't save it in our database, logs, traces or error reports. Your text is sent to **OpenAI** to pick out the symptoms. OpenAI may keep it for up to **30 days** for abuse monitoring under its terms, and doesn't use it to train its models. We never send your location anywhere; distances are worked out on your phone. We only keep counts, like how many results were given at each care level, with no text. For rate limiting we briefly keep a scrambled (hashed) form of your IP address, which is deleted after **24 hours**.

## Sources

All checked 2026-12-17.

1. CDC, Signs and Symptoms of Stroke. https://www.cdc.gov/stroke/signs-symptoms/index.html
2. AHA Newsroom, Knowing stroke signs can save a life. https://newsroom.heart.org/news/knowing-stroke-signs-can-save-a-life-when-every-minute-counts
3. AHA, Warning Signs of a Heart Attack. https://www.heart.org/en/health-topics/heart-attack/warning-signs-of-a-heart-attack
4. NHLBI, Heart Attack Symptoms. https://www.nhlbi.nih.gov/health/heart-attack/symptoms
6. MedlinePlus, Breathing difficulties: first aid. https://medlineplus.gov/ency/article/000007.htm
7. MedlinePlus, Anaphylaxis. https://medlineplus.gov/ency/article/000844.htm
8. ACAAI, Anaphylaxis. https://acaai.org/allergies/symptoms/anaphylaxis/
9. MedlinePlus, Recognizing medical emergencies. https://medlineplus.gov/ency/article/001927.htm
12. CDC HEADS UP, Signs and Symptoms. https://www.cdc.gov/heads-up/signs-symptoms/index.html
13. NIMH, Warning Signs of Suicide. https://www.nimh.nih.gov/health/publications/warning-signs-of-suicide
14. NIMH, Suicide Prevention. https://www.nimh.nih.gov/health/topics/suicide-prevention
15. 988 Suicide & Crisis Lifeline. https://988lifeline.org/
16. CDC, About Sepsis. https://www.cdc.gov/sepsis/about/index.html
17. NHS, Sepsis. https://www.nhs.uk/conditions/sepsis/
18. CDC, About Meningitis. https://www.cdc.gov/meningitis/about/index.html
19. MedlinePlus, Dehydration. https://medlineplus.gov/ency/article/000982.htm
20. CDC, Diabetic Ketoacidosis. https://www.cdc.gov/diabetes/about/diabetic-ketoacidosis.html
21. CDC, Low Blood Sugar. https://www.cdc.gov/diabetes/about/low-blood-sugar-hypoglycemia.html
22. MedlinePlus, Poison control. https://medlineplus.gov/ency/article/002724.htm
23. CDC Hear Her, Urgent Maternal Warning Signs. https://www.cdc.gov/hearher/maternal-warning-signs/index.html

Benchmarks: Semigran et al., BMJ 2015;351:h3480. Hill et al., Med J Aust 2020;212(11):514-519. Levine et al., Lancet Digit Health 2024;6(8):e555-e561.
