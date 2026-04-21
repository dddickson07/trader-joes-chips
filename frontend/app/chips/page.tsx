import { api } from "@/lib/api";
import { SearchBar } from "@/components/SearchBar";
import type { RankedProduct } from "@/lib/types";

export const metadata = { title: "Chips ranked — TJ Ranker" };

export default async function ChipsPage() {
  let chips: RankedProduct[] = [];
  try { chips = await api.chips(100); } catch {}

  return (
    <div className="space-y-6">
      <header className="space-y-1">
        <h1 className="font-display text-4xl font-bold">Chips, ranked</h1>
        <p className="text-tj-ink/70">
          Every Trader Joe&rsquo;s chip we&rsquo;ve indexed, ranked by combined mention
          frequency, sentiment, recency, and source authority.
        </p>
      </header>
      <SearchBar items={chips} placeholder="Search chips..." />
    </div>
  );
}
