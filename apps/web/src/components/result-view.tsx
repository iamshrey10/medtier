"use client";

import { ArrowLeft, Check, MapPin, Phone } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { RESULT_KEY, type RouteResponse } from "@/lib/api";
import {
  factSummary,
  formatDate,
  goHigherText,
  HEADLINES,
  LADDER,
  phoneFact,
  reasonText,
  telHref,
} from "@/lib/copy";
import { useNav } from "@/lib/nav";

const primary =
  "flex min-h-[52px] w-full items-center justify-center gap-2 rounded-[var(--radius-control)] bg-accent text-lg font-bold text-accent-ink";
const secondary =
  "flex min-h-11 w-full items-center justify-center gap-2 rounded-[var(--radius-control)] border-2 border-accent text-base font-semibold text-accent";

export function ResultView() {
  const nav = useNav();
  const [result, setResult] = useState<RouteResponse | null | undefined>(undefined);

  useEffect(() => {
    const raw = sessionStorage.getItem(RESULT_KEY);
    setResult(raw ? (JSON.parse(raw) as RouteResponse) : null);
  }, []);

  if (result === undefined) return null;
  const care = result?.care;
  if (!care) {
    return (
      <div>
        <h1 className="text-2xl font-bold">No result yet</h1>
        <p className="mt-2 text-ink-2">Start on the Care tab to get your care level.</p>
        <Link href="/" className={`${primary} mt-6`}>
          Go to Care
        </Link>
      </div>
    );
  }

  const phone = phoneFact(care.facts);
  const reasons = reasonText(care.reason_codes);
  const toPlaces = care.level !== "home" && care.level !== "pharmacist";

  return (
    <div className="flex flex-col gap-6">
      <button
        type="button"
        onClick={() => {
          nav("/", "back");
        }}
        className="-ml-2 flex min-h-11 w-fit items-center gap-1 px-2 text-base font-semibold text-accent"
      >
        <ArrowLeft size={20} aria-hidden="true" />
        Change my answers
      </button>

      <section aria-labelledby="answer" className="flex flex-col gap-3">
        <h1 id="answer" className="text-2xl font-bold">
          {HEADLINES[care.level]}
        </h1>
        <p className="text-ink-2">{reasons.slice(-2).join(" ")}</p>
        {phone ? (
          <a href={telHref(phone)} className={primary}>
            <Phone size={20} aria-hidden="true" />
            Call {phone}
          </a>
        ) : (
          <Link href="/places" className={primary}>
            <MapPin size={20} aria-hidden="true" />
            {care.level === "urgent_care" ? "Find urgent care" : "Find a pharmacy"}
          </Link>
        )}
        {toPlaces && care.level !== "urgent_care" ? (
          <Link href="/places" className={secondary}>
            <MapPin size={18} aria-hidden="true" />
            Urgent care nearby
          </Link>
        ) : null}
      </section>

      <section aria-labelledby="ladder">
        <h2 id="ladder" className="mb-3 text-lg font-bold">
          Your step on the ladder
        </h2>
        <ol className="flex flex-col gap-2">
          {LADDER.map(({ level, name }, i) => {
            const current = level === care.level;
            return (
              <li
                key={level}
                aria-current={current ? "step" : undefined}
                style={{ animationDelay: `${String(i * 40)}ms` }}
                className={`ladder-step flex min-h-11 items-center justify-between rounded-[var(--radius-control)] border px-3 ${
                  current
                    ? "border-accent bg-tint font-bold text-tint-ink"
                    : "border-rule text-ink-2"
                }`}
              >
                <span>{name}</span>
                {current ? (
                  <span className="flex items-center gap-1 text-sm">
                    <Check size={16} aria-hidden="true" />
                    Recommended
                  </span>
                ) : null}
              </li>
            );
          })}
        </ol>
      </section>

      <section
        aria-labelledby="why"
        className="rounded-[var(--radius-control)] bg-tint p-4 text-tint-ink"
      >
        <h2 id="why" className="mb-2 text-lg font-bold">
          Why this recommendation?
        </h2>
        <ul className="list-disc space-y-1 pl-5">
          {reasons.map((r) => (
            <li key={r}>{r}</li>
          ))}
        </ul>
      </section>

      <section aria-labelledby="higher">
        <h2 id="higher" className="mb-2 text-lg font-bold">
          Go higher if
        </h2>
        <ul className="list-disc space-y-1 pl-5 text-ink-2">
          {goHigherText(care.go_higher_if).map((g) => (
            <li key={g}>{g}</li>
          ))}
        </ul>
        <p className="mt-2 text-ink-2">
          For an emergency, call{" "}
          <a href="tel:911" className="font-bold text-alert underline">
            911
          </a>
          .
        </p>
      </section>

      {care.facts.length > 0 ? (
        <section aria-labelledby="checked">
          <h2 id="checked" className="mb-2 text-lg font-bold">
            Costs and hours checked
          </h2>
          <ul className="space-y-3">
            {care.facts.map((f) => (
              <li key={f.key}>
                <span className="font-semibold">{factSummary(f)}</span>
                <span className="block text-sm text-muted">
                  Source:{" "}
                  <a href={f.source_url} className="underline" target="_blank" rel="noreferrer">
                    {f.source_label}
                  </a>
                  , checked {formatDate(f.last_verified_at)}
                </span>
              </li>
            ))}
          </ul>
        </section>
      ) : null}

      <p className="text-sm text-muted">
        MedTier doesn&apos;t diagnose. It suggests where to go, using rules that still need a
        clinician&apos;s review.
      </p>
    </div>
  );
}
