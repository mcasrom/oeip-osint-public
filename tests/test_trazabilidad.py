import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestTrazabilidad(unittest.TestCase):
    def test_registro_sp573(self):
        result = subprocess.run(
            [sys.executable, "scripts/audit_trazabilidad.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
