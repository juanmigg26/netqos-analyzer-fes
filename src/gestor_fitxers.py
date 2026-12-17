# Lectura de fitxers CSV, simulacio de dades i exportacio a JSON

import csv
import json
from pathlib import Path
import random

from models import ESTAT_LOST, ESTAT_OK, MostraPaquet, SessioEnllac


def carregar_csv(ruta):
    """Llegeix un CSV de mostres, descarta files amb errors i retorna (sessio, avisos)."""
    ruta_path = Path(ruta)
    mostres = []
    avisos = []

    with open(ruta_path, "r", encoding="utf-8") as fitxer:
        lector = csv.reader(fitxer)
        capcalera = next(lector, None)

        if capcalera != ["seq", "timestamp", "rtt_ms", "estat"]:
            raise ValueError("La capcalera del CSV ha de ser: seq,timestamp,rtt_ms,estat")

        num_linia = 2
        for fila in lector:
            if len(fila) != 4:
                avisos.append(f"Linia {num_linia}: nombre de columnes incorrecte (descartada).")
                num_linia += 1
                continue

            try:
                seq = int(fila[0].strip())
                timestamp = fila[1].strip()
                rtt_text = fila[2].strip()
                estat = fila[3].strip().upper()

                if estat != ESTAT_OK and estat != ESTAT_LOST:
                    avisos.append(f"Linia {num_linia}: estat '{estat}' no valid (descartada).")
                    num_linia += 1
                    continue

                if estat == ESTAT_LOST and rtt_text == "":
                    rtt_ms = 0.0
                else:
                    rtt_ms = float(rtt_text)

                if seq < 1 or rtt_ms < 0:
                    avisos.append(f"Linia {num_linia}: valor negatiu o invalid (descartada).")
                    num_linia += 1
                    continue

                mostra = MostraPaquet(seq, timestamp, rtt_ms, estat)
                mostres.append(mostra)

            except ValueError:
                avisos.append(f"Linia {num_linia}: error de format numeric (descartada).")

            num_linia += 1

    sessio = SessioEnllac(ruta_path.stem, "2026-12-18", mostres)
    return sessio, avisos


def generar_simulacio(tipus="estable", n=30):
    """Crea una sessio simulada amb n paquets segons l'escenari triat."""
    sessio = SessioEnllac(f"Simulacio_{tipus}", "2026-12-18")

    for i in range(1, n + 1):
        minuts = i // 60
        segons = i % 60
        timestamp = f"2026-12-18T10:{minuts:02d}:{segons:02d}"

        if tipus == "estable":
            estat = ESTAT_OK
            rtt = round(random.uniform(18.0, 28.0), 2)
        elif tipus == "congestionada":
            if random.random() < 0.04:
                estat = ESTAT_LOST
                rtt = 0.0
            else:
                estat = ESTAT_OK
                rtt = round(random.uniform(110.0, 240.0), 2)
        elif tipus == "microtalls":
            if random.random() < 0.18:
                estat = ESTAT_LOST
                rtt = 0.0
            else:
                estat = ESTAT_OK
                rtt = round(random.uniform(25.0, 70.0), 2)
        else:
            raise ValueError("Tipus de simulacio no valid.")

        mostra = MostraPaquet(i, timestamp, rtt, estat)
        sessio.afegir_mostra(mostra)

    return sessio


def exportar_json(informe, ruta):
    """Desa el diccionari de l'informe en un fitxer JSON."""
    with open(ruta, "w", encoding="utf-8") as fitxer:
        json.dump(informe, fitxer, indent=2, ensure_ascii=False)