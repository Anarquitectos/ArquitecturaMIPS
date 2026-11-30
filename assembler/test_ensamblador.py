import tempfile
import unittest
from pathlib import Path

from assembler.ensamblador import (
    actualizar_testbench,
    obtener_longitud_frase,
)


class CesarTestbenchSyncTests(unittest.TestCase):
    def test_detects_generated_phrase_length(self):
        asm = [
            "# Carga de la frase en RAM (una palabra por caracter)",
            "addi $t6, $zero, 65",
            "sw $t6, 0($zero)",
            "addi $t6, $zero, 32",
            "sw $t6, 4($zero)",
            "# Constantes y registros de control",
            "sw $t6, 8($zero)",
        ]

        self.assertEqual(obtener_longitud_frase(asm), 2)

    def test_updates_expected_length_and_bytes_only_in_generated_regions(self):
        testbench = """\
localparam integer OUTPUT_START_WORD = 18;
    // BEGIN GENERATED CESAR LENGTH
    localparam integer LEN = 10;
    // END GENERATED CESAR LENGTH
        // BEGIN GENERATED CESAR EXPECTED
        expected[0] = 8'd67;
        // END GENERATED CESAR EXPECTED
"""
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "cesar_mips_tb.v"
            ruta.write_text(testbench, encoding="utf-8")

            actualizar_testbench([65, 32, 90], ruta)

            contenido = ruta.read_text(encoding="utf-8")

        self.assertIn("localparam integer LEN = 3;", contenido)
        self.assertIn("expected[0] = 8'd65;", contenido)
        self.assertIn("expected[1] = 8'd32;", contenido)
        self.assertIn("expected[2] = 8'd90;", contenido)
        self.assertIn("localparam integer OUTPUT_START_WORD = 18;", contenido)


if __name__ == "__main__":
    unittest.main()
