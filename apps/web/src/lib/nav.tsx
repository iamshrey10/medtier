"use client";

import { usePathname, useRouter } from "next/navigation";
import { type ReactNode, useCallback, useEffect } from "react";

export type NavKind = "forward" | "back" | "tab" | "none";

// The kind of the page change in progress, read by PageMotion when the new page renders.
let pending: { path: string; kind: NavKind } | null = null;

/**
 * Page changes per docs/DESIGN.md. Only the content area animates, with plain CSS
 * on enter, so taps are never blocked mid-change: 911 and 988 always work.
 * The Emergency screen uses "none" and appears instantly.
 */
export function useNav() {
  const router = useRouter();
  return useCallback(
    (href: string, kind: NavKind) => {
      pending = { path: href.split("?")[0] ?? href, kind };
      router.push(href);
    },
    [router],
  );
}

export function PageMotion({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const kind = pending?.path === pathname ? pending.kind : "none";
  useEffect(() => {
    pending = null;
  }, [pathname]);
  return (
    <div key={pathname} data-nav={kind} className="page-enter flex flex-1 flex-col">
      {children}
    </div>
  );
}
