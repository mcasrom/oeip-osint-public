import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestCoherencia(unittest.TestCase):
    def test_catalogo_datos_y_estudios_cuadran(self):
        result = subprocess.run(
            [sys.executable, "scripts/audit_coherencia.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
