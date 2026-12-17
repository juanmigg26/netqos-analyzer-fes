# Classes del projecte

from typing import List, Optional

ESTAT_OK = "OK"
ESTAT_LOST = "LOST"


class MostraPaquet:
    def __init__(self, seq: int, timestamp: str, rtt_ms: float, estat: str):
        self.seq = seq
        self.timestamp = timestamp
        self.rtt_ms = rtt_ms
        self.estat = estat
        self.perdut = (estat == ESTAT_LOST)

    def __repr__(self) -> str:
        return (
            f"MostraPaquet(seq={self.seq!r}, timestamp={self.timestamp!r}, "
            f"rtt_ms={self.rtt_ms!r}, estat={self.estat!r})"
        )


class SessioEnllac:
    def __init__(self, nom: str, data: str, mostres: Optional[List[MostraPaquet]] = None):
        self.nom = nom
        self.data = data
        self.mostres = list(mostres) if mostres else []

    def total_paquets(self) -> int:
        return len(self.mostres)

    def afegir_mostra(self, mostra: MostraPaquet) -> None:
        self.mostres.append(mostra)

    def mostres_ok(self) -> list:
        return [m for m in self.mostres if not m.perdut]


class PerfilQoS:
    def __init__(self, nom: str, max_latencia: float, max_jitter: float, max_perdua: float):
        self.nom = nom
        self.max_latencia = max_latencia
        self.max_jitter = max_jitter
        self.max_perdua = max_perdua


PERFILS_QOS = (
    PerfilQoS("VoIP", max_latencia=150.0, max_jitter=30.0, max_perdua=1.0),
    PerfilQoS("Videotrucada", max_latencia=200.0, max_jitter=40.0, max_perdua=1.0),
    PerfilQoS("IoT", max_latencia=500.0, max_jitter=100.0, max_perdua=5.0),
    PerfilQoS("Web", max_latencia=300.0, max_jitter=100.0, max_perdua=2.0),
)