# Menu principal per consola (CLI)

from analitzador_qos import generar_informe
from gestor_fitxers import carregar_csv, exportar_json, generar_simulacio


def mostrar_informe(informe):
    m = informe["metriques"]
    print("\n" + "=" * 64)
    print(f" INFORME DE QUALITAT DE XARXA - {informe['sessio']} ({informe['data']})")
    print("=" * 64)
    print(f" Total paquets analitzats : {informe['total_paquets']}")

    if m["latencia_mitjana_ms"] is not None:
        print(
            f" Latencia (mit/min/max)   : "
            f"{m['latencia_mitjana_ms']} / {m['latencia_min_ms']} / {m['latencia_max_ms']} ms"
        )
        print(f" Jitter mitja             : {m['jitter_ms']} ms")
    else:
        print(" Latencia / Jitter        : N/A (cap paquet rebut)")

    print(f" Perdua de paquets        : {m['perdua_paquets_pct']} %")
    print("-" * 64)
    print(f" {'Servei':<16} {'Nota':<6} {'Estat':<10} {'Diagnostic'}")
    print("-" * 64)

    for item in informe["avaluacio_qos"]:
        print(f" {item['servei']:<16} {item['puntuacio']:<6} {item['estat']:<10} {item['motiu']}")

    print("=" * 64)


def preguntar_exportar(informe):
    opcio = input("\nVols desar l'informe en JSON a la carpeta data/? (s/n): ").strip().lower()
    if opcio == "s":
        nom = input("Nom del fitxer (ex: informe_prova.json): ").strip()
        if nom == "":
            nom = "informe_qos.json"
        if not nom.endswith(".json"):
            nom = nom + ".json"

        ruta = "data/" + nom
        try:
            exportar_json(informe, ruta)
            print(f"Informe desat correctament a: {ruta}")
        except OSError as error:
            print(f"No s'ha pogut desar el fitxer: {error}")


def menu():
    while True:
        print("\n--- NETQOS ANALYZER (Versio Beta) ---")
        print("1. Carregar i analitzar un fitxer CSV")
        print("2. Simular una sessio de xarxa")
        print("3. Sortir")

        opcio = input("Tria una opcio (1-3): ").strip()

        if opcio == "1":
            entrada = input("Ruta del CSV [Enter per usar data/exemple_xarxa.csv]: ").strip()
            if entrada == "":
                ruta = "data/exemple_xarxa.csv"
            else:
                ruta = entrada

            try:
                sessio, avisos = carregar_csv(ruta)

                if len(avisos) > 0:
                    print("\nAvisos durant la lectura:")
                    for av in avisos:
                        print("  -", av)

                if sessio.total_paquets() == 0:
                    print("No s'ha trobat cap mostra valida al fitxer.")
                    continue

                informe = generar_informe(sessio)
                mostrar_informe(informe)
                preguntar_exportar(informe)

            except FileNotFoundError:
                print(f"Error: no s'ha trobat el fitxer '{ruta}'.")
            except ValueError as err:
                print(f"Error de format al CSV: {err}")

        elif opcio == "2":
            print("\nEscenaris: 1) Estable  2) Congestionada  3) Micro-talls")
            tipus_op = input("Tria escenari (1-3): ").strip()

            if tipus_op == "1":
                tipus = "estable"
            elif tipus_op == "2":
                tipus = "congestionada"
            elif tipus_op == "3":
                tipus = "microtalls"
            else:
                print("Opcio d'escenari no valida.")
                continue

            sessio = generar_simulacio(tipus, 30)
            informe = generar_informe(sessio)
            mostrar_informe(informe)
            preguntar_exportar(informe)

        elif opcio == "3":
            print("Sortint de NetQoS Analyzer...")
            break
        else:
            print("Opcio no valida. Introdueix 1, 2 o 3.")


if __name__ == "__main__":
    menu()