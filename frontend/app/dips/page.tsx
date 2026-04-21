import { api } from "@/lib/api";
import { SearchBar } from "@/components/SearchBar";
import type { RankedProduct } from "@/lib/types";

export const metadata = { title: "Dips ranked — TJ Ranker" };

export default async function DipsPage() {
  let dips: RankedProduct[] = [];
  try { dips = await api.dips(100); } catch {}

  return (
    <div className="space-y-6">
      <header className="space-y-1">
        <h1 className="font-display text-4xl font-bold">Dips, ranked</h1>
        <p className="text-tj-ink/70">
          Every Trader Joe&rsquo;s dip / salsa / hummus we&rsquo;ve indexed, ranked by
          combined mention frequency, sentiment, recency, and source authority.
        </p>
      </header>
      <SearchBar items={dips} placeholder="Search dips..." />
    </div>
  );
}
