"""Command-line interface and Rich table display helpers for ``sciconst``."""

import argparse
import sys
from rich.console import Console
from rich.table import Table
from .core import CATEGORY_ALIASES, search

def show(query: str, category: str = "all", limit: int = 10) -> None:
    """Render a formatted Rich table of matching constants directly in Python.

    Args:
        query: Constant name, element symbol, or atomic number.
        category: Discipline filter (``"all"``, ``"astro"``, ``"phys"``,
            ``"chem"``, or ``"math"``). Defaults to ``"all"``.
        limit: Maximum number of rows to display. Defaults to ``10``.
    """
    console = Console()
    matches = search(query, category=category, limit=limit)

    if not matches:
        console.print(f"[bold red]No matches found for '{query}'.[/bold red]")
        return

    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Source", style="magenta", width=15)
    table.add_column("Constant / Element", style="bold white")
    table.add_column("Value", style="green", justify="right")
    table.add_column("Unit", style="dim")

    for r in matches:
        table.add_row(r["library"], r["name"], f"{r['value']:.10g}", r["unit"])

    console.print(table)

def main() -> None:
    """Parse CLI arguments and render constant search results to stdout."""
    parser = argparse.ArgumentParser(
        prog="sc",
        description="Search physics, astronomy, math, and periodic table constants.",
    )
    parser.add_argument("query", nargs="+", help="Constant name, element symbol, or atomic number")
    parser.add_argument(
        "-c", "--category",
        default="all",
        type=str.lower,
        choices=list(CATEGORY_ALIASES.keys()),
        help="Filter by discipline: astro, phys, chem, math, all",
    )
    parser.add_argument("-n", "--limit", type=int, default=10, help="Max results to show")
    parser.add_argument("-r", "--raw", action="store_true", help="Print only the top numeric value")
    args = parser.parse_args()

    query_str = " ".join(args.query)

    if args.raw:
        matches = search(query_str, category=args.category, limit=1)
        if not matches:
            sys.exit(1)
        print(repr(matches[0]["value"]))
        return

    show(query_str, category=args.category, limit=args.limit)

if __name__ == "__main__":
    main()
