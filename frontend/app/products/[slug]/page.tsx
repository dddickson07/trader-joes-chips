import Link from "next/link";
import { notFound } from "next/navigation";
import { api } from "@/lib/api";
import { ScoreBreakdown } from "@/components/ScoreBreakdown";

export default async function ProductPage({ params }: { params: { slug: string } }) {
  let detail;
  try {
    detail = await api.product(params.slug);
  } catch {
    notFound();
  }

  const { product, score, rank, sample_mentions } = detail;

  return (
    <div className="space-y-8">
      <div>
        <Link href={product.type === "chip" ? "/chips" : "/dips"} className="text-sm text-tj-red hover:underline">
          &larr; Back to {product.type === "chip" ? "chips" : "dips"}
        </Link>
      </div>

      <header className="space-y-2">
        {rank && (
          <div className="text-sm uppercase tracking-wide text-tj-ink/60">
            Rank #{rank} {product.type === "chip" ? "chip" : "dip"}
          </div>
        )}
        <h1 className="font-display text-4xl font-bold">{product.name}</h1>
        {product.tj_url && (
          <a href={product.tj_url} target="_blank" rel="noreferrer" className="text-sm text-tj-red hover:underline">
            View on traderjoes.com -&gt;
          </a>
        )}
      </header>

      {score ? (
        <ScoreBreakdown score={score} mentions={sample_mentions} />
      ) : (
        <p className="text-tj-ink/60">No mentions indexed yet for this product.</p>
      )}
    </div>
  );
}
