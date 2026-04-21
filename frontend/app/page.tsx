import Link from "next/link";
import { api } from "@/lib/api";
import { RankCard } from "@/components/RankCard";
import type { Combo, RankedProduct } from "@/lib/types";

async function safe<T>(p: Promise<T>, fallback: T): Promise<T> {
  try { return await p; } catch { return fallback; }
}

export default async function Home() {
  const [chips, dips, combos] = await Promise.all([
    safe<RankedProduct[]>(api.chips(3), []),
    safe<RankedProduct[]>(api.dips(3), []),
    safe<Combo[]>(api.combos(3), []),
  ]);

  return (
    <div className="space-y-12">
      <section className="text-center pt-4 pb-2">
        <h1 className="font-display text-5xl sm:text-6xl font-bold text-tj-ink leading-tight">
          The best <span className="text-tj-red">chips</span> &amp;{" "}
          <span className="text-tj-red">dips</span> at Trader Joe&rsquo;s
        </h1>
        <p className="mt-5 text-tj-ink/70 max-w-2xl mx-auto">
          Ranked from public Reddit threads, blog reviews, YouTube transcripts,
          and the official TJ Customer Choice Awards. Updated when you re-run the
          pipeline.
        </p>
      </section>

      <section>
        <SectionHeader title="Top chips" href="/chips" />
        <div className="grid gap-3">
          {chips.length === 0 ? <Empty kind="chips" /> : chips.map((c) => <RankCard key={c.product.id} item={c} />)}
        </div>
      </section>

      <section>
        <SectionHeader title="Top dips" href="/dips" />
        <div className="grid gap-3">
          {dips.length === 0 ? <Empty kind="dips" /> : dips.map((d) => <RankCard key={d.product.id} item={d} />)}
        </div>
      </section>

      <section>
        <SectionHeader title="Top combos" href="/combos" />
        <div className="grid gap-3">
          {combos.length === 0 ? <Empty kind="combos" /> : combos.map((c, i) => (
            <Link
              key={`${c.chip.id}-${c.dip.id}`}
              href="/combos"
              className="bg-white rounded-xl border border-tj-ink/10 p-5 hover:border-tj-red/40 hover:shadow-md transition flex items-center gap-4"
            >
              <div className="text-3xl font-display font-bold text-tj-red w-12 text-right tabular-nums">
                {i + 1}
              </div>
              <div className="flex-1 min-w-0">
                <div className="font-semibold">
                  {c.chip.name} <span className="text-tj-ink/40">+</span> {c.dip.name}
                </div>
                <div className="text-xs text-tj-ink/60 mt-1">
                  {c.count} co-mention{c.count === 1 ? "" : "s"} &middot; sentiment {c.avg_sentiment >= 0 ? "+" : ""}{c.avg_sentiment.toFixed(2)}
                </div>
              </div>
              <div className="text-sm font-mono tabular-nums text-tj-ink/70">{c.score.toFixed(1)}</div>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}

function SectionHeader({ title, href }: { title: string; href: string }) {
  return (
    <div className="flex items-baseline justify-between mb-4">
      <h2 className="font-display text-2xl font-bold">{title}</h2>
      <Link href={href} className="text-sm text-tj-red hover:underline">See all -&gt;</Link>
    </div>
  );
}

function Empty({ kind }: { kind: string }) {
  return (
    <div className="rounded-xl border border-dashed border-tj-ink/15 p-6 text-center text-tj-ink/60 text-sm">
      No {kind} ranked yet. Run <code className="font-mono">tj seed &amp;&amp; tj scrape all &amp;&amp; tj score</code>.
    </div>
  );
}
