import Link from "next/link";
import { Logo } from "./logo";

const button =
  "inline-flex min-h-11 items-center justify-center whitespace-nowrap rounded-full px-2.5 text-sm font-semibold min-[380px]:px-3";

/** Emergency buttons are on every screen and dial straight away. */
export function Header() {
  return (
    <header className="flex flex-wrap items-center justify-between gap-x-2 gap-y-1 px-3 py-3 min-[380px]:px-4">
      <Link href="/" aria-label="MedTier home" className="flex min-h-11 items-center">
        <Logo />
      </Link>
      <div className="flex items-center gap-1.5 min-[380px]:gap-2">
        <a
          href="tel:911"
          aria-label="Call 911, emergency"
          className={`${button} bg-alert text-accent-ink`}
        >
          911 Emergency
        </a>
        <a
          href="tel:988"
          aria-label="Call or text 988, crisis line"
          className={`${button} border-2 border-ink text-ink`}
        >
          988 Crisis
        </a>
      </div>
    </header>
  );
}
