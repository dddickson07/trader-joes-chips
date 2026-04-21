import Link from "next/link";
import type { RankedProduct } from "@/lib/types";

function sentimentColor(s: number): string {
  if (s > 0.3) return "bg-emerald-500";
  if (s > 0) return "bg-emerald-400/70";
  if (s > -0.3) return "bg-amber-400/70";
  return "bg-rose-500";
}

export function RankCard({ item }: { item: RankedProduct }) {
  const { rank, product, score } = item;
  const pct = Math.min(100, Math.max(0, score.score));
  return (
    <Link
      href={`/products/${product.slug}`}
      className="block bg-white rounded-xl border border-tj-ink/10 p-5 hover:border-tj-red/40 hover:shadow-md transition"
    >
      <div className="flex items-center gap-4">
        <div className="text-3xl font-display font-bold text-tj-red w-12 text-right tabular-nums">
          {rank}
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-baseline justify-between gap-3">
            <h3 className="font-semibold text-lg truncate">{product.name}</h3>
            <span className="text-sm font-mono text-tj-ink/70 tabular-nums">
              {score.score.toFixed(1)}
            </span>
          </div>
          <div className="mt-2 h-2 w-full rounded-full bg-tj-ink/5 overflow-hidden">
            <div className="h-full score-bar" style={{ width: `${pct}%` }} />
          </div>
          <div className="mt-2 flex items-center gap-3 text-xs text-tj-ink/60">
            <span>{score.mention_count} mention{score.mention_count === 1 ? "" : "s"}</span>
            <span className="inline-flex items-center gap-1.5">
              <span className={`inline-block w-2 h-2 rounded-full ${sentimentColor(score.avg_sentiment)}`} />
              sentiment {score.avg_sentiment >= 0 ? "+" : ""}{score.avg_sentiment.toFixed(2)}
            </span>
          </div>
        </div>
      </div>
    </Link>
  );
}
