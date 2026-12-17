# Calcul de metriques de xarxa i classificacio QoS

from models import PERFILS_QOS


def calcular_metriques(sessio):
    """Calcula latencia (mitjana, min, max), jitter mitja i % de perdua."""
    total = sessio.total_paquets()
    rebuts = sessio.mostres_ok()

    if total == 0:
        return {
            "latencia_mitjana_ms": None,
            "latencia_min_ms": None,
            "latencia_max_ms": None,
            "jitter_ms": None,
            "perdua_paquets_pct": 100.0,
        }

    perduts = total - len(rebuts)
    perdua_pct = round((perduts / total) * 100, 2)

    if len(rebuts) == 0:
        return {
            "latencia_mitjana_ms": None,
            "latencia_min_ms": None,
            "latencia_max_ms": None,
            "jitter_ms": None,
            "perdua_paquets_pct": perdua_pct,
        }

    suma = 0.0
    lat_min = rebuts[0].rtt_ms
    lat_max = rebuts[0].rtt_ms

    for m in rebuts:
        suma += m.rtt_ms
        if m.rtt_ms < lat_min:
            lat_min = m.rtt_ms
        if m.rtt_ms > lat_max:
            lat_max = m.rtt_ms

    lat_mitjana = round(suma / len(rebuts), 2)

    if len(rebuts) < 2:
        jitter = 0.0
    else:
        suma_dif = 0.0
        for i in range(len(rebuts) - 1):
            dif = abs(rebuts[i + 1].rtt_ms - rebuts[i].rtt_ms)
            suma_dif += dif
        jitter = round(suma_dif / (len(rebuts) - 1), 2)

    return {
        "latencia_mitjana_ms": lat_mitjana,
        "latencia_min_ms": round(lat_min, 2),
        "latencia_max_ms": round(lat_max, 2),
        "jitter_ms": jitter,
        "perdua_paquets_pct": perdua_pct,
    }


def avaluar_perfil(metriques, perfil):
    """Assigna una puntuacio de 0 a 100 i classifica l'enllac per a un perfil QoS."""
    lat = metriques["latencia_mitjana_ms"]
    jit = metriques["jitter_ms"]
    perdua = metriques["perdua_paquets_pct"]

    if lat is None or jit is None:
        return {
            "servei": perfil.nom,
            "puntuacio": 0,
            "estat": "NO APTE",
            "motiu": "Enllac caigut (100% perdua de paquets)",
        }

    puntuacio = 100.0
    problemes = []

    if lat > perfil.max_latencia:
        exces = (lat - perfil.max_latencia) / perfil.max_latencia
        penalitzacio = exces * 40.0
        if penalitzacio > 40.0:
            penalitzacio = 40.0
        puntuacio -= penalitzacio
        problemes.append(f"Latencia elevada (>{perfil.max_latencia} ms)")

    if jit > perfil.max_jitter:
        exces = (jit - perfil.max_jitter) / perfil.max_jitter
        penalitzacio = exces * 30.0
        if penalitzacio > 30.0:
            penalitzacio = 30.0
        puntuacio -= penalitzacio
        problemes.append(f"Jitter excessiu (>{perfil.max_jitter} ms)")

    if perdua > perfil.max_perdua:
        exces = (perdua - perfil.max_perdua) / perfil.max_perdua
        penalitzacio = exces * 50.0
        if penalitzacio > 60.0:
            penalitzacio = 60.0
        puntuacio -= penalitzacio
        problemes.append(f"Perdua de paquets (>{perfil.max_perdua}%)")

    puntuacio_final = round(puntuacio)
    if puntuacio_final < 0:
        puntuacio_final = 0

    if len(problemes) == 0:
        estat = "APTE"
        motiu = "Dins dels llindars"
    elif puntuacio_final >= 50:
        estat = "DEGRADAT"
        motiu = "; ".join(problemes)
    else:
        estat = "NO APTE"
        motiu = "; ".join(problemes)

    return {
        "servei": perfil.nom,
        "puntuacio": puntuacio_final,
        "estat": estat,
        "motiu": motiu,
    }


def generar_informe(sessio, perfils=PERFILS_QOS):
    """Genera un diccionari amb el resum complet de la sessio."""
    metriques = calcular_metriques(sessio)
    avaluacions = []

    for perfil in perfils:
        resultat = avaluar_perfil(metriques, perfil)
        avaluacions.append(resultat)

    return {
        "sessio": sessio.nom,
        "data": sessio.data,
        "total_paquets": sessio.total_paquets(),
        "metriques": metriques,
        "avaluacio_qos": avaluacions,
    }