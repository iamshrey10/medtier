import { describe, expect, it } from "vitest";
import type { Fact } from "./api";
import { factSummary, goHigherText, LADDER, phoneFact, reasonText, telHref } from "./copy";

const fact = (key: string, value: Record<string, unknown>): Fact => ({
  key,
  value,
  source_label: "src",
  source_url: "https://example.org",
  last_verified_at: "2026-12-17",
});

describe("copy", () => {
  it("lists the five ladder steps, most care first", () => {
    expect(LADDER.map((s) => s.level)).toEqual([
      "urgent_care",
      "asu_clinic",
      "asu_after_hours",
      "pharmacist",
      "home",
    ]);
  });

  it("turns codes into sentences and skips unknown ones", () => {
    expect(reasonText(["clinic_closed", "made_up"])).toEqual([
      "ASU Health Services is closed right now.",
    ]);
    expect(goHigherText(["getting_worse"])).toEqual(["It gets worse"]);
  });

  it("hides mild reasons when a stronger one decided the step", () => {
    expect(reasonText(["mild_fever", "sore_throat_with_fever", "clinic_closed"])).toEqual([
      "A sore throat with a fever is worth having checked.",
      "ASU Health Services is closed right now.",
    ]);
    expect(reasonText(["mild_cough"])).toEqual(["A mild cough usually gets better on its own."]);
  });

  it("summarises facts", () => {
    expect(factSummary(fact("ship_copay_er", { amount_usd: 200, waived_if_admitted: true }))).toBe(
      "$200 copay, waived if admitted",
    );
    expect(factSummary(fact("p", { number: "480-965-3349" }))).toBe("480-965-3349");
    expect(factSummary(fact("h", { opens: "08:00", closes: "17:00" }))).toBe(
      "Mon to Fri, 8 AM to 5 PM",
    );
    expect(factSummary(fact("h", { opens: "08:30", closes: "12:00" }))).toBe(
      "Mon to Fri, 8:30 AM to 12 PM",
    );
    expect(factSummary(fact("x", {}))).toBe("src");
  });

  it("finds the phone fact and builds a tel link", () => {
    const facts = [
      fact("asu_health_services_hours", {}),
      fact("asu_health_services_phone", { number: "480-965-3349" }),
    ];
    expect(phoneFact(facts)).toBe("480-965-3349");
    expect(phoneFact([])).toBeUndefined();
    expect(telHref("480-965-3349")).toBe("tel:4809653349");
  });
});
