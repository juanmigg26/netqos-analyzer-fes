# NetQoS Analyzer — Projecte Final FES (2026-2027)

Aplicació de terminal en Python per analitzar la qualitat d'un enllaç de xarxa (latència, jitter i pèrdua de paquets) i avaluar automàticament si compleix els requisits de Qualitat de Servei (QoS) per a diferents aplicacions reals (VoIP, videoconferència, gaming i telemetria IoT).

## Integrants de l'equip
* **Juan Miguel Grisales Herrera**
* **Izan Calvo Castillo**
* **Nicolau Giménez García**

*Grau d'Enginyeria de Telecomunicacions — Universitat Autònoma de Barcelona (UAB)*

---

## De què va el projecte?
Quan fem proves de xarxa bàsiques (com un `ping`), obtenim dades en brut que no ens diuen directament si la connexió és estable per a un servei concret. **NetQoS Analyzer** llegeix registres de paquets des d'un fitxer `.csv` (o genera simulacions de xarxa per fer proves), en calcula els indicadors estadístics principals i aplica un algorisme de puntuació (de 0 a 100) per classificar cada servei com a **APTE**, **DEGRADAT** o **NO APTE**, exportant l'informe final en `.json`.

---

## Estructura del repositori

```text
netqos-analyzer-fes/
├── data/                   # Fitxers CSV de mostra i informes JSON generats
│   └── exemple_xarxa.csv
├── src/
│   ├── __init__.py
│   ├── models.py           # Classes MostraPing, EnllacXarxa i PerfilQoS
│   ├── gestor_fitxers.py   # Lectura/validació de CSV, simulador i exportació JSON
│   ├── analitzador_qos.py  # Algorisme de puntuació i classificació QoS
│   └── main.py             # Menú interactiu per consola (CLI)
├── tests/
│   └── test_analitzador.py # Proves unitàries
└── README.md# netqos-analyzer-fes
