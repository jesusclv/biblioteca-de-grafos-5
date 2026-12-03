# Biblioteca de Grafos - Visualización con Método Spring

## Descripción

Este repositorio corresponde a la quinta etapa de mi biblioteca de grafos en Python 3. En las entregas anteriores el enfoque era generar redes, aplicar algoritmos sobre ellas y exportar archivos para ver el resultado en programas externos. En esta ocasión di un paso distinto: lograr que mi propio programa calcule la posición de cada nodo y dibuje el grafo en tiempo real utilizando Pygame.

La idea central fue implementar el método Spring propuesto por Peter Eades en 1984. Si se explica de forma sencilla, el programa comienza colocando todos los nodos en posiciones aleatorias y luego simula un pequeño sistema físico: las conexiones actúan como resortes que atraen a los nodos unidos para mantenerlos a una distancia cómoda, mientras que los nodos que no están conectados se empujan suavemente entre sí para no amontonarse. Con cada paso, el desorden inicial se va resolviendo hasta formar una figura equilibrada y fácil de leer.

Como también era necesario probar grafos de 500 nodos sin que la animación se volviera lenta, organicé el espacio de dibujo en pequeñas zonas para que cada nodo solo calcule empujes con los vecinos que realmente tiene cerca. Así el movimiento se mantiene fluido sin perder la forma natural de cada red.

## Estructura del proyecto

El proyecto mantiene la organización por módulos que he venido trabajando, sumando los archivos necesarios para el acomodo y la ventana gráfica:

* **grafo.py:** Conserva la estructura base de la biblioteca (nodos, aristas y grafo) junto con los algoritmos de las etapas previas.
* **generadores.py:** Contiene los seis modelos que fabrican los grafos.
* **spring_layout.py:** Es el encargado de calcular las fuerzas de atracción y repulsión para mover los nodos iteración tras iteración.
* **visualizador.py:** Abre la ventana en Pygame, muestra el proceso de acomodo en tiempo real y guarda la captura de pantalla cuando el grafo termina de estabilizarse.
* **main.py:** Despliega un menú sencillo en la consola para elegir cualquiera de los grafos o ejecutarlos todos uno tras otro.
* **capturas/:** Carpeta que reúne las 12 imágenes finales en formato PNG.
* **enlace_de_video.txt:** Archivo de texto que contiene un mensaje junto con el enlace de YouTube donde se puede ver la ejecución completa de las animaciones.

## Modelos evaluados

Se incluyeron los seis modelos de generación de la biblioteca, cada uno probado en dos tamaños distintos (100 nodos y 500 nodos), dando un total de 12 visualizaciones:

1. Malla
2. Erdős-Rényi
3. Gilbert
4. Geográfico Simple
5. Barabási-Albert
6. Dorogovtsev-Mendes

## Video de ejecución y capturas

Para no saturar el repositorio con archivos pesados y facilitar la revisión, uní las 12 grabaciones de pantalla en un solo video subido a YouTube. El enlace correspondiente se encuentra disponible dentro del archivo `enlace_de_video.txt`. Por su parte, las 12 capturas de pantalla del estado final de cada grafo están guardadas directamente en la carpeta `capturas/`.

## Requisitos y cómo ejecutarlo

Para correr el proyecto en tu computadora solo necesitas tener instalado Python 3 y la librería Pygame.

1. Instala Pygame desde la terminal:

```bash
pip install pygame
