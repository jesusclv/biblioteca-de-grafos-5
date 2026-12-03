import math
from typing import Callable, List, Tuple
from grafo import Grafo
from generadores import GeneradorGrafos
from visualizador import visualizar_grafo


def construir_catalogo() -> List[Tuple[str, Callable[[], Grafo]]]:
    """
    Construye el catálogo de los 12 grafos requeridos para el Proyecto 5:
    6 modelos de generación x 2 tamaños (100 y 500 nodos).
    """
    tamanos = [
        (100, (10, 10)),
        (500, (25, 20)),
    ]

    catalogo: List[Tuple[str, Callable[[], Grafo]]] = []
    for n, (filas, cols) in tamanos:
        catalogo.extend([
            (f"Malla_{n}", lambda f=filas, c=cols: GeneradorGrafos.malla(f, c)),
            (f"ErdosRenyi_{n}", lambda tam=n: GeneradorGrafos.erdos_renyi(tam, tam * 3)),
            (f"Gilbert_{n}", lambda tam=n: GeneradorGrafos.gilbert(tam, 6.0 / tam)),
            (
                f"Geografico_{n}",
                lambda tam=n: GeneradorGrafos.geografico(tam, math.sqrt(10 / (math.pi * tam))),
            ),
            (f"BarabasiAlbert_{n}", lambda tam=n: GeneradorGrafos.barabasi_albert(tam, 3)),
            (f"DorogovtsevMendes_{n}", lambda tam=n: GeneradorGrafos.dorogovtsev_mendes(tam)),
        ])
    return catalogo


def main() -> None:
    catalogo = construir_catalogo()

    while True:
        print("\n" + "=" * 62)
        print(" PROYECTO 5 - VISUALIZACIÓN SPRING (P. EADES 1984) EN PYGAME")
        print("=" * 62)
        for idx, (nombre, _) in enumerate(catalogo, start=1):
            print(f"  {idx:2d}. {nombre}")
        print("  13. Ejecutar todos en secuencia (1 al 12)")
        print("   0. Salir")
        print("=" * 62)

        opcion = input("Selecciona el grafo a visualizar: ").strip()

        if opcion == "0":
            print("Programa finalizado.")
            break
        elif opcion == "13":
            for nombre, constructor in catalogo:
                print(f"\n[Cargando] {nombre}...")
                grafo = constructor()
                visualizar_grafo(grafo, nombre)
        elif opcion.isdigit() and 1 <= int(opcion) <= len(catalogo):
            nombre, constructor = catalogo[int(opcion) - 1]
            print(f"\n[Cargando] {nombre}...")
            grafo = constructor()
            visualizar_grafo(grafo, nombre)
        else:
            print("[Aviso] Opción inválida. Ingresa un número entre 0 y 13.")


if __name__ == "__main__":
    main()