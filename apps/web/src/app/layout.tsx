import type { Metadata, Viewport } from "next";
import { Public_Sans } from "next/font/google";
import type { ReactNode } from "react";
import { Header } from "@/components/header";
import { TabBar } from "@/components/tab-bar";
import { PageMotion } from "@/lib/nav";
import "./globals.css";

const publicSans = Public_Sans({
  subsets: ["latin"],
  weight: ["400", "600", "700"],
  variable: "--font-public-sans",
});

export const metadata: Metadata = {
  title: "MedTier: the right level of care",
  description: "Find where to go for care in Tempe and Phoenix, built for international students.",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={publicSans.variable}>
      <body className="mx-auto flex min-h-dvh max-w-[430px] flex-col">
        <Header />
        <main className="flex flex-1 flex-col px-4 pb-6">
          <PageMotion>{children}</PageMotion>
        </main>
        <TabBar />
      </body>
    </html>
  );
}
