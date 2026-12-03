import os
import pygame
from typing import Tuple
from grafo import Grafo
from spring_layout import LayoutSpringEades

# Paleta de colores limpia para video y capturas de pantalla
COLOR_FONDO = (15, 23, 42)
COLOR_HUD = (30, 41, 59)
COLOR_BORDE_HUD = (51, 65, 85)
COLOR_ARISTA = (71, 85, 105)
COLOR_NODO = (56, 189, 248)
COLOR_BORDE_NODO = (224, 242, 254)
COLOR_TEXTO = (241, 245, 249)
COLOR_TEXTO_SEC = (148, 163, 184)
COLOR_VERDE = (74, 222, 128)
COLOR_AMBAR = (251, 191, 36)


def _limites_actuales(layout: LayoutSpringEades) -> Tuple[float, float, float, float]:
    if layout.n == 0:
        return -1.0, 1.0, -1.0, 1.0
    return (
        min(layout.pos_x),
        max(layout.pos_x),
        min(layout.pos_y),
        max(layout.pos_y),
    )


def visualizar_grafo(
    grafo: Grafo,
    nombre_grafo: str,
    carpeta_capturas: str = "capturas",
    ancho: int = 1100,
    alto: int = 760,
    max_iteraciones: int = 220,
    fps: int = 30,
) -> None:
    """
    Abre una ventana de Pygame para visualizar la estabilización del grafo
    con el método Spring de P. Eades (1984).

    Controles:
      - ESPACIO : Iniciar / Pausar simulación (inicia en pausa para facilitar la grabación)
      - R       : Reiniciar a posiciones aleatorias (iteración 0)
      - S       : Guardar captura de pantalla PNG manualmente
      - ESC     : Cerrar ventana y volver al menú
    """
    os.makedirs(carpeta_capturas, exist_ok=True)
    layout = LayoutSpringEades(grafo, max_iteraciones=max_iteraciones)

    pygame.init()
    try:
        pantalla = pygame.display.set_mode((ancho, alto))
        pygame.display.set_caption(f"Spring Layout (Eades 1984) - {nombre_grafo}")
        reloj = pygame.time.Clock()

        fuente_titulo = pygame.font.SysFont(None, 28)
        fuente_info = pygame.font.SysFont(None, 22)

        alto_hud = 76
        margen = 48
        ancho_util = ancho - 2 * margen
        alto_util = alto - alto_hud - 2 * margen
        radio_nodo = 5 if layout.n <= 150 else 3

        # Cámara con suavizado para evitar saltos bruscos durante la grabación
        cam_min_x, cam_max_x, cam_min_y, cam_max_y = _limites_actuales(layout)

        # Inicia en pausa para que puedas empezar a grabar antes del primer movimiento
        en_ejecucion = False
        captura_auto_guardada = False
        mensaje_estado = ""
        corriendo = True

        while corriendo:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    corriendo = False
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        corriendo = False
                    elif evento.key == pygame.K_SPACE:
                        if layout.terminado():
                            layout.reiniciar()
                            cam_min_x, cam_max_x, cam_min_y, cam_max_y = _limites_actuales(layout)
                            captura_auto_guardada = False
                            mensaje_estado = ""
                            en_ejecucion = True
                        else:
                            en_ejecucion = not en_ejecucion
                    elif evento.key == pygame.K_r:
                        layout.reiniciar()
                        cam_min_x, cam_max_x, cam_min_y, cam_max_y = _limites_actuales(layout)
                        en_ejecucion = False
                        captura_auto_guardada = False
                        mensaje_estado = "Reiniciado (presiona ESPACIO)"
                    elif evento.key == pygame.K_s:
                        ruta_png = os.path.join(carpeta_capturas, f"{nombre_grafo}.png")
                        pygame.image.save(pantalla, ruta_png)
                        mensaje_estado = f"Captura guardada: {ruta_png}"

            if en_ejecucion and not layout.terminado():
                layout.paso()

            # Actualizar límites suavizados de cámara
            min_x, max_x, min_y, max_y = _limites_actuales(layout)
            alpha = 0.25
            cam_min_x += (min_x - cam_min_x) * alpha
            cam_max_x += (max_x - cam_max_x) * alpha
            cam_min_y += (min_y - cam_min_y) * alpha
            cam_max_y += (max_y - cam_max_y) * alpha

            rango_x = max(cam_max_x - cam_min_x, 1e-4)
            rango_y = max(cam_max_y - cam_min_y, 1e-4)
            escala = min(ancho_util / rango_x, alto_util / rango_y)

            centro_sim_x = (cam_min_x + cam_max_x) * 0.5
            centro_sim_y = (cam_min_y + cam_max_y) * 0.5
            centro_pan_x = ancho * 0.5
            centro_pan_y = alto_hud + (alto - alto_hud) * 0.5

            # Proyección de todos los nodos a coordenadas de pantalla
            coords_pantalla = [
                (
                    int(centro_pan_x + (layout.pos_x[i] - centro_sim_x) * escala),
                    int(centro_pan_y + (layout.pos_y[i] - centro_sim_y) * escala),
                )
                for i in range(layout.n)
            ]

            # Dibujo del fondo, aristas y nodos
            pantalla.fill(COLOR_FONDO)

            for u, v in layout.aristas_idx:
                pygame.draw.line(pantalla, COLOR_ARISTA, coords_pantalla[u], coords_pantalla[v], 1)

            for cx, cy in coords_pantalla:
                pygame.draw.circle(pantalla, COLOR_NODO, (cx, cy), radio_nodo)
                if radio_nodo >= 5:
                    pygame.draw.circle(pantalla, COLOR_BORDE_NODO, (cx, cy), radio_nodo, 1)

            # Dibujo del encabezado HUD
            pygame.draw.rect(pantalla, COLOR_HUD, (0, 0, ancho, alto_hud))
            pygame.draw.line(pantalla, COLOR_BORDE_HUD, (0, alto_hud), (ancho, alto_hud), 2)

            if layout.terminado():
                etiqueta_estado = "COMPLETADO"
                color_estado = COLOR_VERDE
            elif en_ejecucion:
                etiqueta_estado = "SIMULANDO"
                color_estado = COLOR_VERDE
            else:
                etiqueta_estado = "PAUSADO (ESPACIO para iniciar)"
                color_estado = COLOR_AMBAR

            fps_actual = reloj.get_fps()
            linea_1 = f"{nombre_grafo}  |  Nodos (n): {layout.n}  |  Aristas (m): {layout.m}"
            linea_2 = (
                f"Iteración: {layout.iteracion_actual}/{layout.max_iteraciones}  |  "
                f"FPS: {fps_actual:4.1f}  |  [ESPACIO] Iniciar/Pausar  [R] Reiniciar  [S] Captura  [ESC] Salir"
            )

            surf_1 = fuente_titulo.render(linea_1, True, COLOR_TEXTO)
            surf_2 = fuente_info.render(linea_2, True, COLOR_TEXTO_SEC)
            surf_est = fuente_info.render(etiqueta_estado, True, color_estado)

            pantalla.blit(surf_1, (20, 14))
            pantalla.blit(surf_2, (20, 46))
            pantalla.blit(surf_est, (ancho - surf_est.get_width() - 20, 16))

            if mensaje_estado:
                surf_msg = fuente_info.render(mensaje_estado, True, COLOR_VERDE)
                pantalla.blit(surf_msg, (ancho - surf_msg.get_width() - 20, 46))

            pygame.display.flip()

            # Auto-guardado de la captura final al terminar las iteraciones
            if layout.terminado() and not captura_auto_guardada:
                ruta_png = os.path.join(carpeta_capturas, f"{nombre_grafo}.png")
                pygame.image.save(pantalla, ruta_png)
                captura_auto_guardada = True
                mensaje_estado = f"Captura guardada: {ruta_png}"

            reloj.tick(fps)
    finally:
        pygame.quit()