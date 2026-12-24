import type { Action } from "./api";

/**
 * Emergency numbers live in the app itself, so the Emergency screen works even
 * when the API is down. They mirror data/seed/care_facts.json, and a test keeps
 * the two in sync.
 */
export interface Contact {
  label: string;
  spoken: string;
  href: string;
  number: string;
  source_label?: string;
  source_url?: string;
  last_verified_at?: string;
}

export const CONTACTS = {
  call911: { label: "Call 911", spoken: "Call 911, emergency", href: "tel:911", number: "911" },
  er: {
    label: "Go to the ER now",
    spoken: "Find the nearest emergency room",
    href: "https://www.google.com/maps/search/emergency+room+near+me",
    number: "",
  },
  call988: {
    label: "Call or text 988",
    spoken: "Call or text 988, crisis line",
    href: "tel:988",
    number: "988",
    source_label: "988 Suicide and Crisis Lifeline",
    source_url: "https://988lifeline.org/",
    last_verified_at: "2026-12-17",
  },
  asuCrisis: {
    label: "ASU crisis line 480-921-1006",
    spoken: "Call the ASU crisis line, 480-921-1006",
    href: "tel:4809211006",
    number: "480-921-1006",
    source_label: "ASU Counseling, Open Call and Open Chat",
    source_url: "https://eoss.asu.edu/counseling/services/open-call-and-open-chat",
    last_verified_at: "2026-12-17",
  },
  poison: {
    label: "Poison Help 1-800-222-1222",
    spoken: "Call Poison Help, 1-800-222-1222",
    href: "tel:18002221222",
    number: "1-800-222-1222",
    source_label: "MedlinePlus, Poison control",
    source_url: "https://medlineplus.gov/ency/article/002724.htm",
    last_verified_at: "2026-12-17",
  },
} satisfies Record<string, Contact>;

export interface EmergencyPlan {
  headline: string;
  contacts: Contact[];
}

const PLANS: Record<Action, EmergencyPlan> = {
  "911": { headline: "Call 911 now.", contacts: [CONTACTS.call911] },
  "911_ER": {
    headline: "Call 911 or go to the ER now.",
    contacts: [CONTACTS.call911, CONTACTS.er],
  },
  ER: { headline: "Go to the emergency room now.", contacts: [CONTACTS.er, CONTACTS.call911] },
  "988": {
    headline: "You don't have to face this alone. Reach out now.",
    contacts: [CONTACTS.call988, CONTACTS.asuCrisis, CONTACTS.call911],
  },
  POISON: {
    headline: "Call Poison Help now.",
    contacts: [CONTACTS.poison, CONTACTS.call911],
  },
};

const ORDER: Action[] = ["911", "911_ER", "988", "ER", "POISON"];

export function parseActions(raw: string | undefined): Action[] {
  const wanted = new Set((raw ?? "").split(","));
  const actions = ORDER.filter((a) => wanted.has(a));
  return actions.length > 0 ? actions : ["911"];
}

/** Headline from the most urgent action, then every contact from every action, without repeats. */
export function emergencyPlan(actions: Action[]): EmergencyPlan {
  const ordered = ORDER.filter((a) => actions.includes(a));
  const first = ordered[0] ?? "911";
  const contacts: Contact[] = [];
  for (const action of [first, ...ordered]) {
    for (const contact of PLANS[action].contacts) {
      if (!contacts.includes(contact)) contacts.push(contact);
    }
  }
  return { headline: PLANS[first].headline, contacts };
}

/** Numbers shown under "Other numbers": anything the plan above doesn't already list. */
export function otherNumbers(plan: EmergencyPlan): Contact[] {
  return [CONTACTS.call988, CONTACTS.poison, CONTACTS.asuCrisis].filter(
    (c) => !plan.contacts.includes(c),
  );
}
