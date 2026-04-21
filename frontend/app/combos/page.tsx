import { api } from "@/lib/api";
import { CombosTable } from "@/components/CombosTable";
import type { Combo } from "@/lib/types";

export const metadata = { title: "Best chip + dip combos — TJ Ranker" };

export default async function CombosPage() {
  let combos: Combo[] = [];
  try { combos = await api.combos(100); } catch {}

  return (
    <div className="space-y-6">
      <header className="space-y-1">
        <h1 className="font-display text-4xl font-bold">The best combos</h1>
        <p className="text-tj-ink/70">
          Chip + dip pairs that actually get talked about together. Extracted from
          sentences in Reddit threads, blog posts, YouTube transcripts, and CCA writeups
          where both products appear in the same sentence.
        </p>
      </header>
      <CombosTable combos={combos} />
    </div>
  );
}
