import Link from "next/link";

export function Nav() {
  return (
    <header className="border-b border-tj-ink/10 bg-tj-cream/90 backdrop-blur sticky top-0 z-30">
      <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
        <Link href="/" className="font-display text-2xl font-bold text-tj-red">
          TJ Ranker
        </Link>
        <nav className="flex items-center gap-6 text-sm font-medium">
          <Link href="/chips" className="hover:text-tj-red">Chips</Link>
          <Link href="/dips" className="hover:text-tj-red">Dips</Link>
          <Link href="/combos" className="hover:text-tj-red">Combos</Link>
        </nav>
      </div>
    </header>
  );
}
