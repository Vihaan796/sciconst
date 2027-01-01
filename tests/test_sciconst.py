import subprocess
import sys
import pytest
from sciconst import search, val


def test_python_search_and_val():
    assert pytest.approx(val("speed of light in vacuum"), rel=1e-9) == 299792458.0
    assert pytest.approx(val("Au", category="chem"), rel=1e-3) == 196.96657
    assert search("   ") == []


def test_val_missing_raises():
    with pytest.raises(ValueError):
        val("not_a_real_constant_xyz")


def test_cli_raw_and_exit_code():
    ok = subprocess.run([sys.executable, "-m", "sciconst.cli", "pi", "-c", "math", "-r"], capture_output=True, text=True)
    assert ok.returncode == 0
    assert ok.stdout.strip().startswith("3.14159")

    bad = subprocess.run([sys.executable, "-m", "sciconst.cli", "nonexistent_xyz", "-r"], capture_output=True)
    assert bad.returncode == 1
