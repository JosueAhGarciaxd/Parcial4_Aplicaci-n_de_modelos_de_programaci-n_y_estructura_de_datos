# Implementación de un grafo dirigido ponderado para gestionar rutas logísticas.
# Se importa deque para las filas de recorrido (BFS) y heapq para elegir siempre el menor peso rápido (Dijkstra y Kruskal).
from collections import deque
import heapq


class UnionFind:
    # Agrupa elementos en conjuntos disjuntos y detecta rápido si dos nodos ya están conectados (evita ciclos en Kruskal).
    # Usa compresión de caminos para acortar rutas al buscar y unión por rango para mantener árboles bajos.
    def __init__(self, elementos):
        self.padre = {elem: elem for elem in elementos}
        self.rango = {elem: 0 for elem in elementos}

    def encontrar(self, x):
        # Busca el representante del grupo de x y conecta x directamente a la raíz para futuras consultas más rápidas.
        if self.padre[x] != x:
            self.padre[x] = self.encontrar(self.padre[x])
        return self.padre[x]

    def unir(self, a, b):
        # Une los grupos de a y b si son distintos; devuelve False si ya estaban en el mismo grupo (formarían ciclo).
        raiz_a = self.encontrar(a)
        raiz_b = self.encontrar(b)
        if raiz_a == raiz_b:
            return False
        if self.rango[raiz_a] < self.rango[raiz_b]:
            self.padre[raiz_a] = raiz_b
        elif self.rango[raiz_a] > self.rango[raiz_b]:
            self.padre[raiz_b] = raiz_a
        else:
            self.padre[raiz_b] = raiz_a
            self.rango[raiz_a] += 1
        return True


class GrafoLogistico:
    # Representa una red de puntos (vértices) conectados por rutas con tiempo, costo y sentido; permite cerrar tramos.
    def __init__(self, vertices):
        self.vertices = sorted(vertices)
        # Guarda vecinos y pesos por origen: adyacencia[u][v] = {"tiempo": int, "costo": int, "doble": bool}.
        self.adyacencia = {v: {} for v in self.vertices}
        self.aristas_definidas = []

    def agregar_ruta(self, u, v, tiempo, costo, doble_sentido=True):
        # Registra una ruta de u a v con su tiempo y costo; si es doble sentido, también agrega la vuelta de v a u.
        self.aristas_definidas.append((u, v, tiempo, costo, doble_sentido))
        self.adyacencia[u][v] = {"tiempo": tiempo, "costo": costo, "doble": doble_sentido}
        if doble_sentido:
            self.adyacencia[v][u] = {"tiempo": tiempo, "costo": costo, "doble": doble_sentido}

    def cerrar_ruta(self, u, v, bidireccional=True):
        # Elimina temporalmente la conexión u -> v (y también v -> u si bidireccional es True) para simular bloqueos.
        cerrada = False
        if v in self.adyacencia.get(u, {}):
            del self.adyacencia[u][v]
            cerrada = True
        if bidireccional and u in self.adyacencia.get(v, {}):
            del self.adyacencia[v][u]
            cerrada = True
        return cerrada

    def matriz_adyacencia_tiempos(self):
        # Construye una tabla fila/columna con los tiempos directos entre nodos (0 si no hay conexión directa o es el mismo nodo).
        matriz = []
        for u in self.vertices:
            fila = []
            for v in self.vertices:
                if u == v:
                    fila.append(0)
                elif v in self.adyacencia[u]:
                    fila.append(self.adyacencia[u][v]["tiempo"])
                else:
                    fila.append(0)
            matriz.append(fila)
        return self.vertices, matriz

    # Los recorridos BFS y DFS exploran el grafo desde un punto inicial: BFS avanza por capas usando una cola,
    # mientras DFS profundiza por una rama antes de retroceder (de forma recursiva o con una pila).
    def bfs(self, inicio):
        if inicio not in self.adyacencia:
            raise ValueError(f"Vértice origen '{inicio}' no existe en el grafo.")
        visitados = [inicio]
        cola = deque([inicio])
        while cola:
            actual = cola.popleft()
            for vecino in sorted(self.adyacencia[actual].keys()):
                if vecino not in visitados:
                    visitados.append(vecino)
                    cola.append(vecino)
        return visitados

    def dfs_recursivo(self, inicio, visitados=None):
        if inicio not in self.adyacencia:
            raise ValueError(f"Vértice origen '{inicio}' no existe en el grafo.")
        if visitados is None:
            visitados = []
        visitados.append(inicio)
        for vecino in sorted(self.adyacencia[inicio].keys()):
            if vecino not in visitados:
                self.dfs_recursivo(vecino, visitados)
        return visitados

    def dfs_iterativo(self, inicio):
        if inicio not in self.adyacencia:
            raise ValueError(f"Vértice origen '{inicio}' no existe en el grafo.")
        visitados = []
        pila = [inicio]
        while pila:
            actual = pila.pop()
            if actual not in visitados:
                visitados.append(actual)
                # Se apilan al revés para que al sacar con pop() se visiten en orden alfabético.
                for vecino in sorted(self.adyacencia[actual].keys(), reverse=True):
                    if vecino not in visitados:
                        pila.append(vecino)
        return visitados

    def dijkstra(self, origen, criterio="tiempo"):
        # Calcula el camino de menor acumulado ("tiempo" o "costo") desde el origen a todos los nodos alcanzables.
        # Usa una cola de prioridad (min-heap) para procesar siempre el nodo con menor distancia acumulada hasta ahora.
        if origen not in self.adyacencia:
            raise ValueError(f"Origen '{origen}' inválido.")
        if criterio not in ("tiempo", "costo"):
            raise ValueError("El criterio debe ser 'tiempo' o 'costo'.")

        distancias = {v: float("inf") for v in self.vertices}
        predecesores = {v: None for v in self.vertices}
        distancias[origen] = 0
        cola_prioridad = [(0, origen)]

        while cola_prioridad:
            dist_actual, actual = heapq.heappop(cola_prioridad)
            if dist_actual > distancias[actual]:
                continue
            for vecino, datos in sorted(self.adyacencia[actual].items()):
                peso = datos[criterio]
                nueva_dist = dist_actual + peso
                if nueva_dist < distancias[vecino]:
                    distancias[vecino] = nueva_dist
                    predecesores[vecino] = actual
                    heapq.heappush(cola_prioridad, (nueva_dist, vecino))

        return distancias, predecesores

    def reconstruir_camino(self, predecesores, origen, destino):
        # Retrocede desde el destino usando los predecesores guardados por Dijkstra y luego invierte la lista.
        if origen == destino:
            return [origen]
        if predecesores.get(destino) is None:
            return []
        camino = []
        actual = destino
        while actual is not None:
            camino.append(actual)
            if actual == origen:
                break
            actual = predecesores[actual]
        camino.reverse()
        if not camino or camino[0] != origen:
            return []
        return camino

    def mejor_ruta(self, origen, destino, criterio="tiempo"):
        # Devuelve el recorrido óptimo entre dos puntos y su total; si no hay conexión, devuelve (None, inf).
        distancias, predecesores = self.dijkstra(origen, criterio=criterio)
        costo_total = distancias.get(destino, float("inf"))
        if costo_total == float("inf"):
            return None, float("inf")
        camino = self.reconstruir_camino(predecesores, origen, destino)
        return camino, costo_total

    def ruta_con_parada(self, origen, parada, destino, criterio="tiempo"):
        # Une dos rutas óptimas (origen -> parada y parada -> destino), evitando repetir el nodo de parada.
        camino1, dist1 = self.mejor_ruta(origen, parada, criterio=criterio)
        if camino1 is None:
            return None, float("inf")
        camino2, dist2 = self.mejor_ruta(parada, destino, criterio=criterio)
        if camino2 is None:
            return None, float("inf")
        return camino1 + camino2[1:], dist1 + dist2

    def todos_alcanzables_desde(self, origen="A"):
        # Comprueba si desde el origen se puede llegar a todos los nodos de la red y lista los que quedan aislados.
        visitados = set(self.bfs(origen))
        inalcanzables = [v for v in self.vertices if v not in visitados]
        return len(inalcanzables) == 0, inalcanzables

    def kruskal_doble_sentido(self, criterio="tiempo"):
        # Construye un árbol de expansión mínima (MST) solo con rutas de doble sentido activas:
        # ordena las rutas por menor peso y agrega las que conectan componentes distintos usando UnionFind.
        aristas = []
        vistas = set()
        for u in self.vertices:
            for v, datos in self.adyacencia[u].items():
                if datos["doble"]:
                    clave = tuple(sorted((u, v)))
                    if clave not in vistas:
                        vistas.add(clave)
                        aristas.append((datos[criterio], clave[0], clave[1]))

        aristas.sort(key=lambda item: (item[0], item[1], item[2]))
        uf = UnionFind(self.vertices)
        mst = []
        costo_total = 0

        for peso, u, v in aristas:
            if uf.unir(u, v):
                mst.append((u, v, peso))
                costo_total += peso

        return mst, costo_total