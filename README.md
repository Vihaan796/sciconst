# sciconst

**Fast CLI and Python lookup for physics, astronomy, mathematics, and periodic table constants.**

`sciconst` unifies fundamental constants and atomic weights from standard scientific Python libraries into one instant, fuzzy-searchable tool—so you never have to remember which package holds a constant or what its exact variable name is.

[![PyPi Project link](https://img.shields.io/badge/Python-3.12-blue?logo=python)]((https://pypi.org/project/sciconst/))
[![Python versions](https://img.shields.io/badge/Python-3.12-blue?logo=python)](https://pypi.org)
[![License: MIT](https://img.shields.io/badge/Python-3.12-blue?logo=python)](LICENSE)

## Installation

```bash
pip install sciconst
```

## CLI Usage

```bash
sc "speed of light"
sc planck -c phys -n 3
sc 79 -c chem -r
sc "speed of light" -u km/s     # Convert output to another unit
sc                              # Launch interactive REPL mode
```

To view all CLI options:

```bash
sc --help
```

## Python Usage

```python
import sciconst

c = sciconst.val("speed of light")
data = sciconst.info("planck")  # Returns value, unit, uncertainty, and source library
sciconst.show("hubble", category="astro", limit=5)
```


sciconst.show("hubble", category="astro", limit=5)
```
