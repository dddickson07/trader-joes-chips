"use client";

import { useMemo, useState } from "react";
import type { RankedProduct } from "@/lib/types";
import { RankCard } from "./RankCard";

export function SearchBar({ items, placeholder }: { items: RankedProduct[]; placeholder: string }) {
  const [q, setQ] = useState("");
  const filtered = useMemo(() => {
    const qn = q.trim().toLowerCase();
    if (!qn) return items;
    return items.filter((i) =>
      i.product.name.toLowerCase().includes(qn) ||
      (i.product.slug.toLowerCase().includes(qn))
    );
  }, [q, items]);

  return (
    <div className="space-y-4">
      <div className="relative">
        <input
          type="search"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder={placeholder}
          className="w-full px-4 py-3 rounded-xl border border-tj-ink/15 bg-white focus:border-tj-red focus:ring-2 focus:ring-tj-red/15 outline-none"
        />
        {q && (
          <button
            type="button"
            onClick={() => setQ("")}
            className="absolute right-3 top-1/2 -translate-y-1/2 text-tj-ink/40 hover:text-tj-ink text-sm"
          >
            clear
          </button>
        )}
      </div>
      <div className="grid grid-cols-1 gap-3">
        {filtered.length === 0 && (
          <div className="text-center text-tj-ink/50 py-8">No matches.</div>
        )}
        {filtered.map((item, i) => (
          <RankCard
            key={item.product.id}
            item={q ? { ...item, rank: i + 1 } : item}
          />
        ))}
      </div>
    </div>
  );
}
