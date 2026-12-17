# Proves unitaries i d'integracio del projecte NetQoS Analyzer

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ARREL = Path(__file__).resolve().parents[1]
RUTA_SRC = ARREL / "src"
if str(RUTA_SRC) not in sys.path:
    sys.path.insert(0, str(RUTA_SRC))

from analitzador_qos import calcular_metriques, generar_informe
from gestor_fitxers import carregar_csv, exportar_json, generar_simulacio
from models import MostraPaquet, SessioEnllac


class TestMetriquesIQoS(unittest.TestCase):
    """Comprova els calculs de xarxa i la classificacio QoS."""

    def test_sessio_buida(self):
        sessio = SessioEnllac("Buida", "2026-12-18")
        m = calcular_metriques(sessio)
        self.assertIsNone(m["latencia_mitjana_ms"])
        self.assertIsNone(m["jitter_ms"])
        self.assertEqual(m["perdua_paquets_pct"], 100.0)

    def test_metriques_basiques(self):
        mostres = [
            MostraPaquet(1, "2026-12-01T10:00:01", 22.4, "OK"),
            MostraPaquet(2, "2026-12-01T10:00:02", 25.1, "OK"),
            MostraPaquet(3, "2026-12-01T10:00:03", 0.0, "LOST"),
            MostraPaquet(4, "2026-12-01T10:00:04", 23.8, "OK"),
            MostraPaquet(5, "2026-12-01T10:00:05", 24.0, "OK"),
        ]
        sessio = SessioEnllac("Prova", "2026-12-01", mostres)
        m = calcular_metriques(sessio)

        self.assertEqual(sessio.total_paquets(), 5)
        self.assertAlmostEqual(m["perdua_paquets_pct"], 20.0)
        self.assertAlmostEqual(m["latencia_mitjana_ms"], 23.82)
        self.assertEqual(m["latencia_min_ms"], 22.4)
        self.assertEqual(m["latencia_max_ms"], 25.1)
        self.assertAlmostEqual(m["jitter_ms"], 1.4)

    def test_enllac_caigut(self):
        mostres = [
            MostraPaquet(1, "2026-12-01T10:00:01", 0.0, "LOST"),
            MostraPaquet(2, "2026-12-01T10:00:02", 0.0, "LOST"),
        ]
        sessio = SessioEnllac("Caigut", "2026-12-01", mostres)
        informe = generar_informe(sessio)

        self.assertIsNone(informe["metriques"]["latencia_mitjana_ms"])
        for res in informe["avaluacio_qos"]:
            self.assertEqual(res["estat"], "NO APTE")
            self.assertEqual(res["puntuacio"], 0)

    def test_classificacio_apte(self):
        mostres = [
            MostraPaquet(1, "2026-12-01T10:00:01", 20.0, "OK"),
            MostraPaquet(2, "2026-12-01T10:00:02", 22.0, "OK"),
            MostraPaquet(3, "2026-12-01T10:00:03", 21.0, "OK"),
        ]
        sessio = SessioEnllac("Estable", "2026-12-01", mostres)
        informe = generar_informe(sessio)

        for res in informe["avaluacio_qos"]:
            self.assertEqual(res["estat"], "APTE")
            self.assertEqual(res["puntuacio"], 100)


class TestIntegracioFitxers(unittest.TestCase):
    """Comprova la lectura de CSV, control d'errors i exportacio JSON."""

    def test_carregar_csv_amb_errors_i_exportar_json(self):
        contingut_csv = (
            "seq,timestamp,rtt_ms,estat\n"
            "1,2026-12-01T10:00:01,20.0,OK\n"
            "2,2026-12-01T10:00:02,-5.0,OK\n"
            "3,2026-12-01T10:00:03,abc,OK\n"
            "4,2026-12-01T10:00:04,22.0,OK\n"
        )
        with TemporaryDirectory() as directori:
            ruta_csv = Path(directori) / "prova.csv"
            ruta_csv.write_text(contingut_csv, encoding="utf-8")

            sessio, avisos = carregar_csv(ruta_csv)
            self.assertEqual(sessio.total_paquets(), 2)
            self.assertEqual(len(avisos), 2)

            informe = generar_informe(sessio)
            ruta_json = Path(directori) / "informe.json"
            exportar_json(informe, ruta_json)

            with open(ruta_json, "r", encoding="utf-8") as fitxer:
                recuperat = json.load(fitxer)
            self.assertEqual(recuperat["sessio"], "prova")
            self.assertEqual(recuperat["total_paquets"], 2)

    def test_csv_capcalera_incorrecta(self):
        with TemporaryDirectory() as directori:
            ruta_csv = Path(directori) / "malament.csv"
            ruta_csv.write_text("col1,col2\n1,2\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                carregar_csv(ruta_csv)

    def test_simulacio_tipus_invalid(self):
        sessio = generar_simulacio("estable", 15)
        self.assertEqual(sessio.total_paquets(), 15)
        with self.assertRaises(ValueError):
            generar_simulacio("desconegut", 10)


if __name__ == "__main__":
    unittest.main(verbosity=2) 