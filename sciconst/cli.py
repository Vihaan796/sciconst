"""Command-line interface and Rich table display helpers for ``sciconst``."""

import argparse
import shlex
import sys
from astropy import units as u
from rich.console import Console
from rich.table import Table

from .core import CATEGORY_ALIASES, search


def convert_val(num: float, src_str: str, dst_str: str) -> float:
    clean = "u" if src_str == "u (Da)" else src_str.replace("^", "**")
    return float((num * u.Unit(clean)).to(u.Unit(dst_str)).value)


def show(query: str, category: str = "all", limit: int = 10, unit: str | None = None) -> None:
    """Render a formatted Rich table of matching constants directly in Python."""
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
        val, display_unit = r["value"], r["unit"]
        if unit:
            try:
                val = convert_val(val, display_unit, unit)
                display_unit = unit
            except (ValueError, u.UnitConversionError):
                console.print(f"[bold red]Cannot convert '{display_unit}' to '{unit}'.[/bold red]")
                return
        table.add_row(r["library"], r["name"], f"{val:.10g}", display_unit)

    console.print(table)


def repl_loop(parser: argparse.ArgumentParser, run_fn) -> None:
    console = Console()
    console.print("[cyan]sciconst interactive mode. Type a query or 'exit' to quit.[/cyan]")
    while True:
        try:
            line = input("sc> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line.lower() in {"exit", "quit"}:
            break
        if line:
            try:
                run_fn(parser.parse_args(shlex.split(line)), in_repl=True)
            except (SystemExit, Exception):
                continue


def main() -> None:
    """Parse CLI arguments and render constant search results to stdout."""
    parser = argparse.ArgumentParser(
        prog="sc",
        description="Search physics, astronomy, math, and periodic table constants.",
    )
    parser.add_argument("query", nargs="*", help="Constant name, element symbol, or atomic number")
    parser.add_argument(
        "-c", "--category",
        default="all",
        type=str.lower,
        choices=list(CATEGORY_ALIASES.keys()),
        help="Filter by discipline: astro, phys, chem, math, all",
    )
    parser.add_argument("-n", "--limit", type=int, default=10, help="Max results to show")
    parser.add_argument("-r", "--raw", action="store_true", help="Print only the top numeric value")
    parser.add_argument("-u", "--unit", default=None, help="Convert output to target unit (e.g. km/s, eV*s)")

    def run_args(parsed: argparse.Namespace, in_repl: bool = False) -> None:
        if not parsed.query:
            return
        query_str = " ".join(parsed.query)
        if parsed.raw:
            matches = search(query_str, category=parsed.category, limit=1)
            if not matches:
                if not in_repl:
                    sys.exit(1)
                return
            val = matches[0]["value"]
            if parsed.unit:
                val = convert_val(val, matches[0]["unit"], parsed.unit)
            print(repr(val))
            return
        show(query_str, category=parsed.category, limit=parsed.limit, unit=parsed.unit)

    args = parser.parse_args()
    if not args.query:
        repl_loop(parser, run_args)
    else:
        run_args(args)


if __name__ == "__main__":
    main()
