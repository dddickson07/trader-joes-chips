import type { Metadata } from "next";
import "./globals.css";
import { Nav } from "@/components/Nav";

export const metadata: Metadata = {
  title: "TJ Ranker — Best Trader Joe's Chips & Dips",
  description:
    "Data-driven rankings of Trader Joe's chips, dips, and combos based on Reddit, blogs, YouTube, and Customer Choice Awards.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col">
        <Nav />
        <main className="flex-1 max-w-5xl mx-auto px-6 py-10 w-full">{children}</main>
        <footer className="border-t border-tj-ink/10 mt-16">
          <div className="max-w-5xl mx-auto px-6 py-6 text-xs text-tj-ink/60">
            Built from public Reddit, blog, YouTube, and TJ Customer Choice Awards data.
            Mention frequency is used as a proxy for popularity since TJ does not publish
            purchase data. Not affiliated with Trader Joe&apos;s.
          </div>
        </footer>
      </body>
    </html>
  );
}
