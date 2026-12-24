import { emergencyPlan, otherNumbers, parseActions } from "@/lib/emergency";
import { formatDate } from "@/lib/copy";

/** Appears instantly, no animation. Works without the API. */
export default async function EmergencyPage({
  searchParams,
}: {
  searchParams: Promise<{ a?: string }>;
}) {
  const { a } = await searchParams;
  const plan = emergencyPlan(parseActions(a));
  const [first, ...rest] = plan.contacts;
  const others = otherNumbers(plan);
  const sourced = [...plan.contacts, ...others].filter((c) => c.source_url);
  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-bold">{plan.headline}</h1>
      {first ? (
        <a
          href={first.href}
          aria-label={first.spoken}
          className="flex min-h-16 items-center justify-center rounded-[var(--radius-control)] bg-alert text-xl font-bold text-accent-ink"
        >
          {first.label}
        </a>
      ) : null}
      {rest.map((c) => (
        <a
          key={c.label}
          href={c.href}
          aria-label={c.spoken}
          className="flex min-h-[52px] items-center justify-center rounded-[var(--radius-control)] border-2 border-ink text-lg font-semibold"
        >
          {c.label}
        </a>
      ))}
      <section aria-labelledby="other-numbers" className="mt-4">
        <h2 id="other-numbers" className="mb-2 text-lg font-bold">
          Other numbers
        </h2>
        <ul className="space-y-2">
          {others.map((c) => (
            <li key={c.label}>
              <a
                href={c.href}
                aria-label={c.spoken}
                className="flex min-h-11 items-center font-semibold text-accent underline"
              >
                {c.label}
              </a>
            </li>
          ))}
        </ul>
      </section>
      <ul className="space-y-1 text-sm text-muted">
        {sourced.map((c) => (
          <li key={c.label}>
            {c.number}:{" "}
            <a href={c.source_url} className="underline">
              {c.source_label}
            </a>
            , checked {formatDate(c.last_verified_at ?? "")}
          </li>
        ))}
      </ul>
    </div>
  );
}
