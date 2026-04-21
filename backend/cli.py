"""Typer CLI: `tj` entrypoint for seeding, scraping, scoring, and serving."""
from __future__ import annotations

import logging

import typer
from rich.console import Console
from rich.table import Table

from backend.db import SessionLocal
from backend.db.seed import init_db, seed_products
from backend.scrapers import persist_docs

app = typer.Typer(help="Trader Joe's Chips & Dips Ranker", no_args_is_help=True)
scrape_app = typer.Typer(help="Run scrapers")
app.add_typer(scrape_app, name="scrape")

console = Console()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


@app.command()
def seed() -> None:
    """Initialize the DB and load products_seed.json."""
    init_db()
    n = seed_products()
    console.print(f"[green]Seeded {n} products.[/green]")


@scrape_app.command("reddit")
def scrape_reddit(
    limit: int = typer.Option(75, help="Submissions per query"),
    comments: int = typer.Option(50, help="Top comments per submission"),
) -> None:
    from backend.scrapers import reddit
    docs = reddit.fetch(limit_per_query=limit, comment_limit=comments)
    db = SessionLocal()
    try:
        m, c = persist_docs(db, docs)
    finally:
        db.close()
    console.print(f"[green]Reddit:[/green] {len(docs)} docs -> {m} new mentions, {c} co-mentions")


@scrape_app.command("cca")
def scrape_cca() -> None:
    from backend.scrapers import customer_choice
    docs = customer_choice.fetch()
    db = SessionLocal()
    try:
        m, c = persist_docs(db, docs)
    finally:
        db.close()
    console.print(f"[green]CCA:[/green] {len(docs)} docs -> {m} new mentions, {c} co-mentions")


@scrape_app.command("blogs")
def scrape_blogs() -> None:
    from backend.scrapers import blogs
    docs = blogs.fetch()
    db = SessionLocal()
    try:
        m, c = persist_docs(db, docs)
    finally:
        db.close()
    console.print(f"[green]Blogs:[/green] {len(docs)} docs -> {m} new mentions, {c} co-mentions")


@scrape_app.command("stub")
def scrape_stub() -> None:
    """Load realistic stub fixture data (no creds required)."""
    from backend.scrapers import stub
    docs = stub.fetch()
    db = SessionLocal()
    try:
        m, c = persist_docs(db, docs)
    finally:
        db.close()
    console.print(f"[green]Stub:[/green] {len(docs)} docs -> {m} new mentions, {c} co-mentions")


@scrape_app.command("youtube")
def scrape_youtube() -> None:
    from backend.scrapers import youtube
    docs = youtube.fetch()
    db = SessionLocal()
    try:
        m, c = persist_docs(db, docs)
    finally:
        db.close()
    console.print(f"[green]YouTube:[/green] {len(docs)} docs -> {m} new mentions, {c} co-mentions")


@scrape_app.command("all")
def scrape_all() -> None:
    """Run every scraper sequentially (CCA + blogs + YouTube + Reddit)."""
    scrape_cca()
    scrape_blogs()
    scrape_youtube()
    scrape_reddit()


@app.command()
def score() -> None:
    """Recompute Score and ComboScore tables from existing mentions."""
    from backend.pipeline.score import score_all
    db = SessionLocal()
    try:
        n_p, n_c = score_all(db)
    finally:
        db.close()
    console.print(f"[green]Scored:[/green] {n_p} products, {n_c} combos")


@app.command()
def top(
    type: str = typer.Argument("chip", help="chip or dip"),
    n: int = typer.Option(10, "--n", "-n", help="how many to show"),
) -> None:
    """Print the top N chips or dips."""
    from backend.api.routes._helpers import ranked_products_by_type
    from backend.db.models import ProductType
    pt = ProductType.CHIP if type.lower().startswith("chip") else ProductType.DIP

    db = SessionLocal()
    try:
        rows = ranked_products_by_type(db, pt, n)
    finally:
        db.close()

    table = Table(title=f"Top {n} {type}s")
    table.add_column("#", justify="right")
    table.add_column("Name")
    table.add_column("Score", justify="right")
    table.add_column("Mentions", justify="right")
    table.add_column("Sent", justify="right")
    for r in rows:
        table.add_row(
            str(r.rank), r.product.name, f"{r.score.score:.1f}",
            str(r.score.mention_count), f"{r.score.avg_sentiment:+.2f}",
        )
    console.print(table)


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1"),
    port: int = typer.Option(8000),
    reload: bool = typer.Option(False),
) -> None:
    """Start the FastAPI server."""
    import uvicorn
    uvicorn.run("backend.api.main:app", host=host, port=port, reload=reload)


if __name__ == "__main__":
    app()
