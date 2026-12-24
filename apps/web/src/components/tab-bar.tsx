"use client";

import { BookOpen, HeartPulse, MapPin, Pill } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useNav } from "@/lib/nav";

const tabs = [
  { href: "/", label: "Care", Icon: HeartPulse },
  { href: "/places", label: "Places", Icon: MapPin },
  { href: "/medicines", label: "Medicines", Icon: Pill },
  { href: "/learn", label: "Learn", Icon: BookOpen },
] as const;

/** Lives in the root layout, so it stays put while pages change. */
export function TabBar() {
  const pathname = usePathname();
  const nav = useNav();
  return (
    <nav
      aria-label="Main"
      className="sticky bottom-0 border-t border-rule bg-field pb-[env(safe-area-inset-bottom)]"
    >
      <ul className="grid grid-cols-4">
        {tabs.map(({ href, label, Icon }) => {
          const current = href === "/" ? pathname === "/" : pathname.startsWith(href);
          return (
            <li key={href}>
              <Link
                href={href}
                aria-current={current ? "page" : undefined}
                onClick={(e) => {
                  if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
                  e.preventDefault();
                  nav(href, "tab");
                }}
                className={`flex min-h-14 flex-col items-center justify-center gap-0.5 text-sm font-semibold ${
                  current ? "text-accent" : "text-muted"
                }`}
              >
                <Icon size={22} aria-hidden="true" strokeWidth={current ? 2.5 : 2} />
                {label}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
