"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import type { Combo } from "@/lib/types";

type SortKey = "score" | "count" | "sentiment";

export function CombosTable({ combos }: { combos: Combo[] }) {
  const [q, setQ] = useState("");
  const [sortKey, setSortKey] = useState<SortKey>("score");

  const visible = useMemo(() => {
    const qn = q.trim().toLowerCase();
    let v = combos;
    if (qn) {
      v = v.filter(
        (c) =>
          c.chip.name.toLowerCase().includes(qn) ||
          c.dip.name.toLowerCase().includes(qn)
      );
    }
    return [...v].sort((a, b) => {
      if (sortKey === "score") return b.score - a.score;
      if (sortKey === "count") return b.count - a.count;
      return b.avg_sentiment - a.avg_sentiment;
    });
  }, [combos, q, sortKey]);

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row gap-3 sm:items-center sm:justify-between">
        <input
          type="search"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Filter by chip or dip name..."
          className="flex-1 px-4 py-2.5 rounded-xl border border-tj-ink/15 bg-white focus:border-tj-red focus:ring-2 focus:ring-tj-red/15 outline-none"
        />
        <div className="flex items-center gap-2 text-sm">
          <span className="text-tj-ink/60">Sort by</span>
          {(["score", "count", "sentiment"] as SortKey[]).map((k) => (
            <button
              key={k}
              type="button"
              onClick={() => setSortKey(k)}
              className={`px-3 py-1.5 rounded-full border ${
                sortKey === k
                  ? "bg-tj-red text-white border-tj-red"
                  : "bg-white border-tj-ink/15 hover:border-tj-red/40"
              }`}
            >
              {k}
            </button>
          ))}
        </div>
      </div>

      <div className="rounded-xl border border-tj-ink/10 overflow-hidden bg-white">
        <table className="w-full text-sm">
          <thead className="bg-tj-cream text-tj-ink/60 text-xs uppercase tracking-wide">
            <tr>
              <th className="text-right px-4 py-3 w-12">#</th>
              <th className="text-left px-4 py-3">Chip</th>
              <th className="text-left px-4 py-3">Dip</th>
              <th className="text-right px-4 py-3 w-20">Score</th>
              <th className="text-right px-4 py-3 w-16">Count</th>
              <th className="text-right px-4 py-3 w-20">Sentiment</th>
            </tr>
          </thead>
          <tbody>
            {visible.length === 0 && (
              <tr>
                <td colSpan={6} className="text-center text-tj-ink/50 py-10">
                  No combos found. Run the scrapers + score, then check back.
                </td>
              </tr>
            )}
            {visible.map((c, i) => (
              <tr key={`${c.chip.id}-${c.dip.id}`} className="border-t border-tj-ink/5 align-top">
                <td className="text-right px-4 py-3 font-display font-bold text-tj-red tabular-nums">{i + 1}</td>
                <td className="px-4 py-3">
                  <Link href={`/products/${c.chip.slug}`} className="font-medium hover:text-tj-red">
                    {c.chip.name}
                  </Link>
                </td>
                <td className="px-4 py-3">
                  <Link href={`/products/${c.dip.slug}`} className="font-medium hover:text-tj-red">
                    {c.dip.name}
                  </Link>
                  {c.sample_snippet && (
                    <p className="text-xs text-tj-ink/60 mt-1 italic line-clamp-2">
                      &ldquo;{c.sample_snippet}&rdquo;
                      {c.sample_url && (
                        <>
                          {" "}
                          <a href={c.sample_url} target="_blank" rel="noreferrer" className="text-tj-red not-italic hover:underline">
                            source
                          </a>
                        </>
                      )}
                    </p>
                  )}
                </td>
                <td className="text-right px-4 py-3 font-mono tabular-nums">{c.score.toFixed(1)}</td>
                <td className="text-right px-4 py-3 font-mono tabular-nums text-tj-ink/70">{c.count}</td>
                <td className={`text-right px-4 py-3 font-mono tabular-nums ${c.avg_sentiment >= 0 ? "text-emerald-700" : "text-rose-700"}`}>
                  {c.avg_sentiment >= 0 ? "+" : ""}{c.avg_sentiment.toFixed(2)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
