"""Core indexing and search engine for scientific constants and elements."""

import difflib
import math
from functools import lru_cache

CATEGORY_ALIASES = {
    "all": "all",
    "phys": "physics", "physics": "physics", "p": "physics",
    "astro": "astronomy", "astronomy": "astronomy", "a": "astronomy",
    "chem": "chemistry", "chemistry": "chemistry", "c": "chemistry",
    "math": "math", "m": "math",
}


def _normalize_category(category: str) -> str:
    cat = CATEGORY_ALIASES.get(category.strip().lower())
    if cat is None:
        raise ValueError(f"Unknown category '{category}'. Choose from: all, physics, astronomy, chemistry, math.")
    return cat


@lru_cache(maxsize=8)
def get_records(category: str = "All") -> list[dict]:
    """Load and cache constants and periodic table elements by category."""
    cat = _normalize_category(category)
    records = []

    if cat in ("all", "math"):
        import numpy as np
        import sympy

        for lib_name, mod in [("math", math), ("numpy", np)]:
            for name in dir(mod):
                if not name.startswith("_"):
                    val = getattr(mod, name)
                    if isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val):
                        records.append({
                            "category": "Math",
                            "library": lib_name,
                            "name": name,
                            "value": float(val),
                            "unit": "dimensionless",
                            "uncertainty": 0.0,
                            "search_key": name.lower(),
                        })

        for name in dir(sympy):
            val = getattr(sympy, name)
            if isinstance(val, sympy.core.numbers.NumberSymbol):
                records.append({
                    "category": "Math",
                    "library": "sympy",
                    "name": name,
                    "value": float(val.evalf()),
                    "unit": "dimensionless",
                    "uncertainty": 0.0,
                    "search_key": name.lower(),
                })

    if cat in ("all", "physics"):
        import scipy.constants

        for name, (val, unit, unc) in scipy.constants.physical_constants.items():
            records.append({
                "category": "Physics",
                "library": "scipy.codata",
                "name": name,
                "value": float(val),
                "unit": unit,
                "uncertainty": float(unc),
                "search_key": name.lower(),
            })

    if cat in ("all", "astronomy"):
        from astropy import constants as astro

        for name in dir(astro):
            val = getattr(astro, name)
            if isinstance(val, astro.Constant):
                label = f"{name} — {val.name}"
                records.append({
                    "category": "Astronomy",
                    "library": "astropy",
                    "name": label,
                    "value": float(val.value),
                    "unit": str(val.unit),
                    "uncertainty": float(val.uncertainty or 0.0),
                    "search_key": label.lower(),
                })

    if cat in ("all", "chemistry"):
        import periodictable

        for el in periodictable.elements:
            if el.number == 0:
                continue
            label = f"#{el.number} {el.symbol} — {el.name.capitalize()}"
            records.append({
                "category": "Chemistry",
                "library": "periodic_table",
                "name": label,
                "value": float(el.mass),
                "unit": "u (Da)",
                "uncertainty": 0.0,
                "search_key": f"{el.number} {el.symbol.lower()} {el.name.lower()}",
            })

    return records


def search(query: str, category: str = "All", limit: int = 10) -> list[dict]:
    """Search scientific constants and elements by name, symbol, or atomic number."""
    q = query.strip().lower()
    if not q:
        return []

    pool = get_records(category)

    matches = [r for r in pool if q in r["search_key"]]
    if matches:
        matches.sort(
            key=lambda r: (
                q not in r["search_key"].split(),
                not r["name"].lower().startswith(q),
                len(r["name"]),
            )
        )
        return matches[:limit]

    all_keys = list({r["search_key"] for r in pool})
    close_keys = difflib.get_close_matches(q, all_keys, n=limit, cutoff=0.65)
    rank_map = {k: i for i, k in enumerate(close_keys)}

    fuzzy_matches = [r for r in pool if r["search_key"] in rank_map]
    fuzzy_matches.sort(key=lambda r: rank_map[r["search_key"]])
    return fuzzy_matches[:limit]


def val(query: str, category: str = "All") -> float:
    """Return the numeric float value of the top matching constant or element."""
    matches = search(query, category=category, limit=1)
    if not matches:
        raise ValueError(f"No constant found matching '{query}'")
    return matches[0]["value"]


def info(query: str, category: str = "All") -> dict:
    """Return value, unit, uncertainty, and metadata for the top matching constant."""
    matches = search(query, category=category, limit=1)
    if not matches:
        raise ValueError(f"No constant found matching '{query}'")
    return {k: v for k, v in matches[0].items() if k != "search_key"}
