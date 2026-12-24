import type { Fact, Level } from "./api";

export const LADDER: { level: Level; name: string }[] = [
  { level: "urgent_care", name: "Urgent care" },
  { level: "asu_clinic", name: "ASU Health Services" },
  { level: "asu_after_hours", name: "ASU after-hours line" },
  { level: "pharmacist", name: "Pharmacist" },
  { level: "home", name: "Home care" },
];

export const HEADLINES: Record<Level, string> = {
  home: "You can likely look after this at home.",
  pharmacist: "Talk to a pharmacist today.",
  asu_clinic: "Call ASU Health Services today.",
  asu_after_hours: "Call the ASU after-hours line.",
  urgent_care: "Go to urgent care today.",
};

const REASONS: Record<string, string> = {
  no_symptoms_picked:
    "Right now MedTier only checks typed words for warning signs, so a nurse should hear the rest from you.",
  mild_cough: "A mild cough usually gets better on its own.",
  mild_headache: "A mild headache usually gets better on its own.",
  mild_fever: "A pharmacist can suggest over-the-counter options for a mild fever.",
  mild_sore_throat: "A pharmacist can suggest over-the-counter options for a mild sore throat.",
  mild_stomach_pain: "A pharmacist can suggest over-the-counter options for mild stomach pain.",
  sore_throat_with_fever: "A sore throat with a fever is worth having checked.",
  fever_3_days_or_more: "A fever that has lasted 3 days or more should be checked.",
  stomach_pain_2_days_or_more: "Stomach pain that has lasted 2 days or more should be checked.",
  lasting_7_days_or_more: "Symptoms that last a week or more should be checked.",
  getting_worse: "Symptoms that are getting worse should be seen today.",
  clinic_open: "ASU Health Services is taking appointments now.",
  clinic_closed: "ASU Health Services is closed right now.",
};

const GO_HIGHER: Record<string, string> = {
  new_warning_sign: "You notice a warning sign, like trouble breathing, chest pain or confusion",
  getting_worse: "It gets worse",
  fever_3_days_or_more: "Your fever lasts 3 days or more",
  not_better_in_7_days: "You are not better in 7 days",
};

/** Sentences for the reason codes. "mild_*" reasons only show when nothing stronger decided the step. */
export function reasonText(codes: string[]): string[] {
  const stronger = codes.some((c) => !c.startsWith("mild_") && !c.startsWith("clinic_"));
  return codes
    .filter((c) => !(stronger && c.startsWith("mild_")))
    .flatMap((c) => (c in REASONS ? [REASONS[c] as string] : []));
}

export const goHigherText = (codes: string[]) =>
  codes.flatMap((c) => (c in GO_HIGHER ? [GO_HIGHER[c] as string] : []));

/** "480-965-3349" -> "tel:4809653349" */
export const telHref = (number: string) => `tel:${number.replace(/\D/g, "")}`;

export function phoneFact(facts: Fact[]): string | undefined {
  const fact = facts.find((f) => f.key.endsWith("_phone"));
  const number = fact?.value.number;
  return typeof number === "string" ? number : undefined;
}

export function formatDate(iso: string): string {
  return new Date(`${iso}T12:00:00`).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

/** One short line for a fact, e.g. "$25 copay" or "Mon to Fri, 8 AM to 5 PM". */
export function factSummary(fact: Fact): string {
  const v = fact.value;
  if (typeof v.amount_usd === "number") {
    return `$${String(v.amount_usd)} copay${v.waived_if_admitted === true ? ", waived if admitted" : ""}`;
  }
  if (typeof v.number === "string") return v.number;
  if (typeof v.opens === "string" && typeof v.closes === "string") {
    return `Mon to Fri, ${clock(v.opens)} to ${clock(v.closes)}`;
  }
  return fact.source_label;
}

function clock(hhmm: string): string {
  const [h = 0, m = 0] = hhmm.split(":").map(Number);
  const suffix = h >= 12 ? "PM" : "AM";
  const hour = h % 12 === 0 ? 12 : h % 12;
  return m === 0
    ? `${String(hour)} ${suffix}`
    : `${String(hour)}:${String(m).padStart(2, "0")} ${suffix}`;
}
