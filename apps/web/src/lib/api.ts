/** Shapes of POST /v1/route. Written by hand until the generated client exists. */

export type Symptom = "fever" | "sore_throat" | "cough" | "headache" | "stomach_pain";
export type Insurance = "asu_ship" | "other" | "none";
export type Action = "911" | "911_ER" | "ER" | "988" | "POISON";
export type Level = "home" | "pharmacist" | "asu_after_hours" | "asu_clinic" | "urgent_care";

export interface RouteRequest {
  text: string;
  symptoms: Symptom[];
  days: number | null;
  worse: boolean;
  insurance: Insurance;
}

export interface Fact {
  key: string;
  value: Record<string, unknown>;
  source_label: string;
  source_url: string;
  last_verified_at: string;
}

export interface Care {
  level: Level;
  need: number;
  reason_codes: string[];
  go_higher_if: string[];
  facts: Fact[];
}

export interface RouteResponse {
  emergency: boolean;
  primary: Action | null;
  actions: Action[];
  rule_ids: string[];
  care: Care | null;
}

export class TooLongError extends Error {}

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function postRoute(body: RouteRequest): Promise<RouteResponse> {
  const response = await fetch(`${API_URL}/v1/route`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (response.status === 422) {
    const detail = (await response.json()) as { code?: string };
    if (detail.code === "text_too_long") throw new TooLongError();
  }
  if (!response.ok) throw new Error(`route failed: ${String(response.status)}`);
  return (await response.json()) as RouteResponse;
}

/** The result is kept in this tab only, so symptom text never lands in a URL or history. */
export const RESULT_KEY = "medtier:last-result";
