import type { Mention, Score } from "@/lib/types";

const SOURCE_LABEL: Record<Mention["source"], string> = {
  reddit: "Reddit",
  blog: "Blog",
  youtube: "YouTube",
  cca: "TJ Customer Choice Awards",
};

function StatBox({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg bg-tj-cream border border-tj-ink/10 px-3 py-2">
      <div className="text-[10px] uppercase tracking-wide text-tj-ink/50">{label}</div>
      <div className="font-mono tabular-nums text-tj-ink">{value}</div>
    </div>
  );
}

export function ScoreBreakdown({ score, mentions }: { score: Score; mentions: Mention[] }) {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 text-sm">
        <StatBox label="Score" value={score.score.toFixed(1)} />
        <StatBox label="Mentions" value={String(score.mention_count)} />
        <StatBox label="Sentiment" value={`${score.avg_sentiment >= 0 ? "+" : ""}${score.avg_sentiment.toFixed(2)}`} />
        <StatBox label="Recency" value={score.recency_score.toFixed(2)} />
        <StatBox label="Authority" value={score.authority_score.toFixed(2)} />
      </div>

      <div>
        <h3 className="font-semibold mb-3 text-tj-ink">What people are saying</h3>
        {mentions.length === 0 && (
          <p className="text-sm text-tj-ink/50">No mentions yet — run the scrapers.</p>
        )}
        <ul className="space-y-3">
          {mentions.map((m) => (
            <li key={m.id} className="rounded-lg bg-white border border-tj-ink/10 p-4">
              <div className="flex items-center justify-between text-xs text-tj-ink/60 mb-2">
                <span className="inline-flex items-center gap-2">
                  <span className="px-2 py-0.5 rounded-full bg-tj-cream border border-tj-ink/10 text-tj-ink/70">
                    {SOURCE_LABEL[m.source] ?? m.source}
                  </span>
                  {m.author && <span>u/{m.author}</span>}
                  {m.posted_at && <span>{new Date(m.posted_at).toLocaleDateString()}</span>}
                </span>
                <span className={`font-mono tabular-nums ${m.sentiment >= 0 ? "text-emerald-700" : "text-rose-700"}`}>
                  {m.sentiment >= 0 ? "+" : ""}{m.sentiment.toFixed(2)}
                </span>
              </div>
              <p className="text-sm leading-relaxed">{m.snippet}</p>
              {m.source_url && (
                <a
                  href={m.source_url}
                  target="_blank"
                  rel="noreferrer"
                  className="text-xs text-tj-red hover:underline mt-2 inline-block"
                >
                  View source -&gt;
                </a>
              )}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
