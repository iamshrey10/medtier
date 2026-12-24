import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { CONTACTS, emergencyPlan, otherNumbers, parseActions } from "./emergency";

describe("emergencyPlan", () => {
  it("puts 911 first for a 911 rule", () => {
    expect(emergencyPlan(["911"]).contacts[0]).toBe(CONTACTS.call911);
  });

  it("shows 988, then the ASU crisis line, then 911 for self-harm", () => {
    expect(emergencyPlan(["988"]).contacts).toEqual([
      CONTACTS.call988,
      CONTACTS.asuCrisis,
      CONTACTS.call911,
    ]);
  });

  it("shows both 911 and the ER for sepsis and pregnancy signs", () => {
    expect(emergencyPlan(["911_ER"]).contacts).toEqual([CONTACTS.call911, CONTACTS.er]);
  });

  it("keeps every contact from every action, most urgent first, without repeats", () => {
    const plan = emergencyPlan(["POISON", "988", "911"]);
    expect(plan.headline).toBe("Call 911 now.");
    expect(plan.contacts).toEqual([
      CONTACTS.call911,
      CONTACTS.call988,
      CONTACTS.asuCrisis,
      CONTACTS.poison,
    ]);
  });
});

describe("otherNumbers", () => {
  it("lists only numbers the plan doesn't already show", () => {
    expect(otherNumbers(emergencyPlan(["911"]))).toEqual([
      CONTACTS.call988,
      CONTACTS.poison,
      CONTACTS.asuCrisis,
    ]);
    expect(otherNumbers(emergencyPlan(["988"]))).toEqual([CONTACTS.poison]);
  });
});

describe("parseActions", () => {
  it("ignores unknown values and falls back to 911", () => {
    expect(parseActions("ER,nope")).toEqual(["ER"]);
    expect(parseActions(undefined)).toEqual(["911"]);
    expect(parseActions("<script>")).toEqual(["911"]);
  });
});

describe("built-in numbers match the seed file", () => {
  const seed = JSON.parse(
    readFileSync(new URL("../../../../data/seed/care_facts.json", import.meta.url), "utf8"),
  ) as { key: string; value: { number?: string }; source_url: string; last_verified_at: string }[];
  const byKey = new Map(seed.map((f) => [f.key, f]));

  it.each([
    ["crisis_lifeline_988", CONTACTS.call988],
    ["asu_crisis_line_phone", CONTACTS.asuCrisis],
    ["poison_help_phone", CONTACTS.poison],
  ] as const)("%s", (key, contact) => {
    const fact = byKey.get(key);
    expect(fact?.value.number).toBe(contact.number);
    expect(fact?.source_url).toBe(contact.source_url);
    expect(fact?.last_verified_at).toBe(contact.last_verified_at);
    expect(contact.href.replace("tel:", "")).toBe(contact.number.replace(/\D/g, ""));
  });
});
