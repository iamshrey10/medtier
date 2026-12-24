/** Teal rounded square with a three-step staircase, then the wordmark. */
export function Logo() {
  return (
    <span className="flex items-center gap-2">
      <svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true">
        <rect width="32" height="32" rx="8" fill="var(--color-accent)" />
        <path d="M7 25v-5h5v-5h5v-5h8v15z" fill="var(--color-accent-ink)" />
      </svg>
      <span className="text-base font-bold min-[380px]:text-lg">MedTier</span>
    </span>
  );
}
