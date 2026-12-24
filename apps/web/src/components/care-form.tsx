"use client";

import { ArrowRight, Info, LoaderCircle, ShieldCheck } from "lucide-react";
import { type SyntheticEvent, useEffect, useState } from "react";
import { type Insurance, postRoute, RESULT_KEY, type Symptom, TooLongError } from "@/lib/api";
import { useNav } from "@/lib/nav";

const MAX = 1000;
const SYMPTOMS: { id: Symptom; label: string }[] = [
  { id: "fever", label: "Fever" },
  { id: "sore_throat", label: "Sore throat" },
  { id: "cough", label: "Cough" },
  { id: "headache", label: "Headache" },
  { id: "stomach_pain", label: "Stomach pain" },
];
const INSURANCE: { id: Insurance; label: string }[] = [
  { id: "asu_ship", label: "ASU student plan (UnitedHealthcare)" },
  { id: "other", label: "Other insurance" },
  { id: "none", label: "No insurance" },
];
const INSURANCE_KEY = "medtier:insurance";

const chip =
  "min-h-11 rounded-full border px-4 text-base font-semibold transition-colors duration-[120ms]";
const chipOff = "border-rule-strong bg-field text-ink active:bg-paper-3";
const chipOn = "border-accent bg-accent text-accent-ink";

export function CareForm() {
  const nav = useNav();
  const [text, setText] = useState("");
  const [symptoms, setSymptoms] = useState<Symptom[]>([]);
  const [days, setDays] = useState("");
  const [worse, setWorse] = useState(false);
  const [insurance, setInsurance] = useState<Insurance>("asu_ship");
  const [busy, setBusy] = useState(false);
  const [slow, setSlow] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    // Remembered on this phone only.
    const saved = localStorage.getItem(INSURANCE_KEY);
    if (saved === "asu_ship" || saved === "other" || saved === "none") setInsurance(saved);
  }, []);

  const tooLong = text.length > MAX;

  function toggle(id: Symptom) {
    setSymptoms((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s, id]));
  }

  async function submit(event: SyntheticEvent) {
    event.preventDefault();
    if (tooLong || busy) return;
    setBusy(true);
    setError("");
    // Fast answers show no spinner at all.
    const timer = setTimeout(() => {
      setSlow(true);
    }, 300);
    try {
      const result = await postRoute({
        text,
        symptoms,
        days: days === "" ? null : Number(days),
        worse,
        insurance,
      });
      if (result.emergency) {
        nav(`/emergency?a=${result.actions.join(",")}`, "none");
        return;
      }
      sessionStorage.setItem(RESULT_KEY, JSON.stringify(result));
      nav("/result", "forward");
    } catch (e) {
      setError(
        e instanceof TooLongError
          ? `Please keep it under ${String(MAX)} characters.`
          : "We couldn't reach MedTier. If this is an emergency, call 911 now.",
      );
    } finally {
      clearTimeout(timer);
      setBusy(false);
      setSlow(false);
    }
  }

  return (
    <form onSubmit={(e) => void submit(e)} className="flex flex-1 flex-col gap-4" noValidate>
      <h1 className="text-2xl font-bold">
        <label htmlFor="symptoms">Not feeling well?</label>
      </h1>
      <div className="flex flex-1 flex-col">
        <textarea
          id="symptoms"
          value={text}
          onChange={(e) => {
            setText(e.target.value);
          }}
          placeholder="Tell us what is going on, in your own words"
          aria-describedby="symptoms-count"
          aria-invalid={tooLong}
          className="min-h-28 flex-1 resize-none rounded-[var(--radius-control)] border border-rule-strong bg-field p-3 text-base placeholder:text-muted"
        />
        <p
          id="symptoms-count"
          aria-live="polite"
          className={`mt-1 text-sm ${tooLong ? "font-semibold text-alert" : "text-muted"} ${
            text.length > MAX - 100 ? "" : "sr-only"
          }`}
        >
          {text.length.toLocaleString()} of {MAX.toLocaleString()} characters
          {tooLong ? ". Please shorten it. Nothing is cut for you." : ""}
        </p>
      </div>

      <div role="group" aria-labelledby="chips-label">
        <p id="chips-label" className="mb-2 text-sm font-semibold text-ink-2">
          Or tap to start
        </p>
        <div className="flex flex-wrap gap-2">
          {SYMPTOMS.map(({ id, label }) => {
            const on = symptoms.includes(id);
            return (
              <button
                key={id}
                type="button"
                aria-pressed={on}
                onClick={() => {
                  toggle(id);
                }}
                className={`${chip} ${on ? chipOn : chipOff}`}
              >
                {label}
              </button>
            );
          })}
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <label htmlFor="days" className="text-sm font-semibold text-ink-2">
          Started
        </label>
        <select
          id="days"
          value={days}
          onChange={(e) => {
            setDays(e.target.value);
          }}
          className="min-h-11 rounded-[var(--radius-control)] border border-rule-strong bg-field px-3 text-base"
        >
          <option value="">Not sure</option>
          <option value="0">Today</option>
          <option value="1">1 to 2 days ago</option>
          <option value="3">3 to 6 days ago</option>
          <option value="7">A week or more ago</option>
        </select>
        <button
          type="button"
          aria-pressed={worse}
          onClick={() => {
            setWorse((w) => !w);
          }}
          className={`${chip} ${worse ? chipOn : chipOff}`}
        >
          Getting worse
        </button>
      </div>

      <div className="flex items-center gap-2 rounded-[var(--radius-control)] bg-paper-2 px-3 py-1">
        <ShieldCheck size={20} aria-hidden="true" className="shrink-0 text-tint-ink" />
        <label htmlFor="insurance" className="sr-only">
          Insurance
        </label>
        <select
          id="insurance"
          value={insurance}
          onChange={(e) => {
            const value = e.target.value as Insurance;
            setInsurance(value);
            localStorage.setItem(INSURANCE_KEY, value);
          }}
          className="min-h-11 w-full bg-transparent text-base font-semibold text-tint-ink"
        >
          {INSURANCE.map(({ id, label }) => (
            <option key={id} value={id}>
              {label}
            </option>
          ))}
        </select>
      </div>

      <div>
        <button
          type="submit"
          disabled={busy}
          className="flex min-h-[52px] w-full items-center justify-center gap-2 rounded-[var(--radius-control)] bg-accent text-lg font-bold text-accent-ink active:opacity-90 disabled:opacity-80"
        >
          {slow ? (
            <LoaderCircle
              size={20}
              aria-hidden="true"
              className="animate-spin motion-reduce:animate-none"
            />
          ) : null}
          Find my care level
          {slow ? null : <ArrowRight size={20} aria-hidden="true" />}
        </button>
        <p aria-live="polite" className="mt-2 min-h-5 text-sm">
          {error ? (
            <span className="font-semibold text-alert">{error}</span>
          ) : slow ? (
            <span className="text-muted">Checking for warning signs</span>
          ) : null}
        </p>
      </div>

      <p className="flex gap-2 text-sm text-muted">
        <Info size={16} aria-hidden="true" className="mt-0.5 shrink-0" />
        Fixed rules check your words for warning signs and choose the care level. Nothing you type
        is saved.
      </p>
    </form>
  );
}
