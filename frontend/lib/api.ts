import type { Combo, ProductDetail, RankedProduct, SearchHit } from "./types";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function getJson<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    ...init,
    next: { revalidate: 300, ...((init as any)?.next ?? {}) },
  });
  if (!res.ok) {
    throw new Error(`API ${path} failed: ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  chips: (limit = 50) => getJson<RankedProduct[]>(`/chips?limit=${limit}`),
  dips: (limit = 50) => getJson<RankedProduct[]>(`/dips?limit=${limit}`),
  combos: (limit = 50, opts?: { chip?: string; dip?: string; min_count?: number }) => {
    const p = new URLSearchParams({ limit: String(limit) });
    if (opts?.chip) p.set("chip", opts.chip);
    if (opts?.dip) p.set("dip", opts.dip);
    if (opts?.min_count) p.set("min_count", String(opts.min_count));
    return getJson<Combo[]>(`/combos?${p.toString()}`);
  },
  product: (slug: string) => getJson<ProductDetail>(`/products/${slug}`),
  search: (q: string, type?: "chip" | "dip") => {
    const p = new URLSearchParams({ q });
    if (type) p.set("type", type);
    return getJson<SearchHit[]>(`/search?${p.toString()}`);
  },
};
