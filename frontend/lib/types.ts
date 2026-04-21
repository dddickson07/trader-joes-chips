export type Product = {
  id: number;
  slug: string;
  name: string;
  type: "chip" | "dip";
  image_url: string | null;
  tj_url: string | null;
  description: string | null;
};

export type Score = {
  score: number;
  mention_count: number;
  avg_sentiment: number;
  recency_score: number;
  authority_score: number;
};

export type RankedProduct = {
  rank: number;
  product: Product;
  score: Score;
};

export type Mention = {
  id: number;
  source: "reddit" | "blog" | "youtube" | "cca";
  source_url: string | null;
  author: string | null;
  posted_at: string | null;
  snippet: string;
  sentiment: number;
  upvotes: number;
};

export type ProductDetail = {
  product: Product;
  score: Score | null;
  rank: number | null;
  sample_mentions: Mention[];
};

export type Combo = {
  rank: number;
  chip: Product;
  dip: Product;
  score: number;
  count: number;
  avg_sentiment: number;
  sample_snippet: string | null;
  sample_url: string | null;
};

export type SearchHit = {
  product: Product;
  score: number | null;
  mention_count: number;
};
