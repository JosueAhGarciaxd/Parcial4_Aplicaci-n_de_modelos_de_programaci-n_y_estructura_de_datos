# Red Logistica Inteligente — Parcial Unidad 4

Proyecto integrador desarrollado en **Python 3** para la asignatura *Aplicacion de modelos de programacion y estructura de datos* (Grupo 03, Universidad Francisco Gavidia)[cite: 1, 19]. Combina un arbol binario de busqueda autobalanceado (**AVL**) para gestionar el inventario de paquetes y un **grafo dirigido ponderado** para calcular rutas entre ocho centros de distribucion (`A` a `H`).

## Estructura del repositorio

* `avl.py`: Implementacion de `NodoAVL` y `ArbolAVL` con insercion, eliminacion por sucesor inorden, rotaciones simples y dobles, busqueda con conteo de comparaciones, recorridos (preorden, inorden, postorden y por niveles), altura y conteo de hojas[cite: 1, 21].
* `grafo.py`: Implementacion de `GrafoLogistico` (listas de adyacencia dirigidas con pesos `(tiempo, costo)` y matriz de tiempos), recorridos `BFS` y `DFS` (recursivo e iterativo), `Dijkstra` con `heapq` por tiempo o costo, rutas con parada obligatoria, cierre de rutas, deteccion de rutas criticas y `Kruskal` con `Union-Find`[cite: 1, 21].
* `despacho.py`: Modulo de integracion (`despachar`) que localiza el paquete en el AVL, calcula la ruta segun prioridad y controla errores ante codigos inexistentes, destinos inalcanzables o entradas invalidas[cite: 1, 21].
* `pruebas.py`: Suite de 14 pruebas unitarias con `unittest` que validan rotaciones, eliminaciones, recorridos, caminos minimos, cierres de ruta, Kruskal y casos borde[cite: 1, 14].
* `main.py`: Script principal que ejecuta los escenarios de las Partes A, B y C (comparacion BST vs. AVL, matrices, rutas, cierres y despachos)[cite: 1, 21].

## Requisitos y ejecucion

Requiere **Python 3** (utiliza unicamente biblioteca estandar como `collections`, `heapq`, `math` y `unittest`)[cite: 1, 14, 16].

Desde la raiz del proyecto en terminal o Git Bash:

```bash
python main.py
