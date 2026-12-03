import math
import random
from collections import defaultdict
from typing import Dict, List, Set, Tuple, Union
from grafo import Grafo

NodoID = Union[int, str]


class LayoutSpringEades:
    """
    Calcula la disposición 2D de un grafo mediante el algoritmo de resortes
    de P. Eades (1984) con optimización de rejilla espacial para lograr
    complejidad O(m + n) por iteración.
    """

    def __init__(
        self,
        grafo: Grafo,
        c1: float = 2.0,
        c2: float = 1.0,
        c3: float = 1.0,
        c4: float = 0.1,
        max_iteraciones: int = 220,
        radio_corte: float = 3.5,
    ):
        self.grafo = grafo
        self.c1 = c1
        self.c2 = c2
        self.c3 = c3
        self.c4 = c4
        self.max_iteraciones = max_iteraciones
        self.radio_corte = radio_corte * c2

        # Indexación numérica para máximo rendimiento en cada cuadro de Pygame
        self.ids: List[NodoID] = list(grafo.nodos.keys())
        self.n: int = len(self.ids)
        self.id_a_idx: Dict[NodoID, int] = {
            nid: idx for idx, nid in enumerate(self.ids)
        }

        self.aristas_idx: List[Tuple[int, int]] = []
        self.adyacencia: List[Set[int]] = [set() for _ in range(self.n)]

        for arista in grafo.obtener_todas_las_aristas():
            u = self.id_a_idx[arista.fuente.id]
            v = self.id_a_idx[arista.destino.id]
            if u != v and v not in self.adyacencia[u]:
                self.aristas_idx.append((u, v))
                self.adyacencia[u].add(v)
                self.adyacencia[v].add(u)

        self.m: int = len(self.aristas_idx)

        # Límite suave de simulación para evitar que nodos aislados se alejen al infinito
        self.limite: float = max(6.0, math.sqrt(max(self.n, 1)) * self.c2 * 1.8)

        self.pos_x: List[float] = [0.0] * self.n
        self.pos_y: List[float] = [0.0] * self.n
        self.iteracion_actual: int = 0
        self.reiniciar()

    def reiniciar(self) -> None:
        """Coloca todos los vértices en posiciones iniciales aleatorias."""
        rango_inicial = max(2.0, math.sqrt(max(self.n, 1)) * self.c2 * 0.6)
        self.pos_x = [random.uniform(-rango_inicial, rango_inicial) for _ in range(self.n)]
        self.pos_y = [random.uniform(-rango_inicial, rango_inicial) for _ in range(self.n)]
        self.iteracion_actual = 0

    def terminado(self) -> bool:
        return self.iteracion_actual >= self.max_iteraciones

    def paso(self) -> bool:
        """
        Ejecuta una iteración completa del algoritmo de Eades en O(m + n).
        Devuelve True si avanzó una iteración o False si ya alcanzó el máximo.
        """
        if self.n == 0 or self.iteracion_actual >= self.max_iteraciones:
            return False

        n = self.n
        pos_x = self.pos_x
        pos_y = self.pos_y
        adyacencia = self.adyacencia
        c1, c2, c3, c4 = self.c1, self.c2, self.c3, self.c4

        fx = [0.0] * n
        fy = [0.0] * n

        # ------------------------------------------------------------------
        # 1. REPULSIÓN ENTRE NODOS NO ADYACENTES: c3 / d^2 — O(n) con rejilla
        # ------------------------------------------------------------------
        inv_celda = 1.0 / self.radio_corte
        radio_sq = self.radio_corte * self.radio_corte
        rejilla: Dict[Tuple[int, int], List[int]] = defaultdict(list)

        for i in range(n):
            cx = math.floor(pos_x[i] * inv_celda)
            cy = math.floor(pos_y[i] * inv_celda)
            rejilla[(cx, cy)].append(i)

        # Solo 4 celdas vecinas "hacia adelante" para evaluar cada par exactamente una vez
        desplazamientos_vecinos = ((1, 0), (-1, 1), (0, 1), (1, 1))

        for (cx, cy), nodos_celda in rejilla.items():
            k = len(nodos_celda)

            # Pares dentro de la misma celda
            for a in range(k):
                u = nodos_celda[a]
                ux, uy = pos_x[u], pos_y[u]
                ady_u = adyacencia[u]
                for b in range(a + 1, k):
                    v = nodos_celda[b]
                    if v in ady_u:
                        continue
                    dx = ux - pos_x[v]
                    dy = uy - pos_y[v]
                    dist_sq = dx * dx + dy * dy
                    if dist_sq < radio_sq:
                        if dist_sq < 1e-8:
                            dx = random.uniform(-0.01, 0.01) or 0.01
                            dy = random.uniform(-0.01, 0.01)
                            dist = math.hypot(dx, dy)
                        else:
                            dist = math.sqrt(dist_sq)
                        dist_ef = dist if dist > 0.05 else 0.05
                        fuerza = c3 / (dist_ef * dist_ef)
                        comp_x = (dx / dist) * fuerza
                        comp_y = (dy / dist) * fuerza
                        fx[u] += comp_x
                        fy[u] += comp_y
                        fx[v] -= comp_x
                        fy[v] -= comp_y

            # Pares con las 4 celdas vecinas
            for ox, oy in desplazamientos_vecinos:
                otra_celda = rejilla.get((cx + ox, cy + oy))
                if not otra_celda:
                    continue
                for u in nodos_celda:
                    ux, uy = pos_x[u], pos_y[u]
                    ady_u = adyacencia[u]
                    for v in otra_celda:
                        if v in ady_u:
                            continue
                        dx = ux - pos_x[v]
                        dy = uy - pos_y[v]
                        dist_sq = dx * dx + dy * dy
                        if dist_sq < radio_sq:
                            if dist_sq < 1e-8:
                                dx = random.uniform(-0.01, 0.01) or 0.01
                                dy = random.uniform(-0.01, 0.01)
                                dist = math.hypot(dx, dy)
                            else:
                                dist = math.sqrt(dist_sq)
                            dist_ef = dist if dist > 0.05 else 0.05
                            fuerza = c3 / (dist_ef * dist_ef)
                            comp_x = (dx / dist) * fuerza
                            comp_y = (dy / dist) * fuerza
                            fx[u] += comp_x
                            fy[u] += comp_y
                            fx[v] -= comp_x
                            fy[v] -= comp_y

        # ------------------------------------------------------------------
        # 2. ATRACCIÓN LOGARÍTMICA ENTRE ADYACENTES: c1 * log(d / c2) — O(m)
        # ------------------------------------------------------------------
        for u, v in self.aristas_idx:
            dx = pos_x[v] - pos_x[u]
            dy = pos_y[v] - pos_y[u]
            dist = math.hypot(dx, dy)
            if dist < 1e-6:
                dx = 1e-4
                dy = 0.0
                dist = 1e-4

            fuerza = c1 * math.log(dist / c2)
            comp_x = (dx / dist) * fuerza
            comp_y = (dy / dist) * fuerza
            fx[u] += comp_x
            fy[u] += comp_y
            fx[v] -= comp_x
            fy[v] -= comp_y

        # ------------------------------------------------------------------
        # 3. ACTUALIZACIÓN DE POSICIONES: c4 * F (con enfriamiento) — O(n)
        # ------------------------------------------------------------------
        progreso = self.iteracion_actual / max(self.max_iteraciones, 1)
        desplazamiento_max = c2 * (0.65 * (1.0 - 0.85 * progreso))
        limite = self.limite

        for i in range(n):
            dx = c4 * fx[i]
            dy = c4 * fy[i]
            mag = math.hypot(dx, dy)
            if mag > desplazamiento_max:
                escala = desplazamiento_max / mag
                dx *= escala
                dy *= escala

            nx = pos_x[i] + dx
            ny = pos_y[i] + dy

            if nx < -limite:
                nx = -limite
            elif nx > limite:
                nx = limite

            if ny < -limite:
                ny = -limite
            elif ny > limite:
                ny = limite

            pos_x[i] = nx
            pos_y[i] = ny

        self.iteracion_actual += 1
        return True