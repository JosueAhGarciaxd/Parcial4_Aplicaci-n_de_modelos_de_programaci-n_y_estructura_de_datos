# Script principal para ejecutar y mostrar los resultados de las Partes A, B y C del parcial.
import math
from avl import ArbolAVL
from despacho import (
    INVENTARIO_INICIAL,
    LOTE_ORDENADO,
    METADATOS_PAQUETES,
    PAQUETES_CONSULTA,
    construir_avl_logistico,
    construir_grafo_red,
    despachar,
)


# Inserta n elementos ordenados en un BST simple para medir altura y comparaciones en el peor caso.
class NodoBSTSimple:
    def __init__(self, clave):
        self.clave = clave
        self.izq = None
        self.der = None


def insertar_bst_simple(raiz, clave):
    if raiz is None:
        return NodoBSTSimple(clave)
    actual = raiz
    while True:
        if clave < actual.clave:
            if actual.izq is None:
                actual.izq = NodoBSTSimple(clave)
                break
            actual = actual.izq
        elif clave > actual.clave:
            if actual.der is None:
                actual.der = NodoBSTSimple(clave)
                break
            actual = actual.der
        else:
            break
    return raiz


# Calcula la altura de forma iterativa para evitar RecursionError en árboles degenerados grandes.
def altura_bst_simple(raiz):
    if raiz is None:
        return -1
    altura = -1
    actual = raiz
    while actual is not None:
        altura += 1
        actual = actual.der
    return altura


def buscar_mayor_bst_simple(raiz):
    comps = 0
    actual = raiz
    while actual is not None:
        comps += 1
        if actual.der is None:
            return actual.clave, comps
        actual = actual.der
    return None, comps


def buscar_mayor_avl(avl):
    comps = 0
    actual = avl.raiz
    while actual is not None:
        comps += 1
        if actual.der is None:
            return actual.codigo, comps
        actual = actual.der
    return None, comps


def imprimir_matriz_tiempos(grafo):
    encabezados, matriz = grafo.matriz_adyacencia_tiempos()
    print("      " + " ".join(f"{v:>3}" for v in encabezados))
    for i, fila_etiqueta in enumerate(encabezados):
        valores = " ".join(f"{val:>3}" for val in matriz[i])
        print(f"{fila_etiqueta:>4}  {valores}")


def main():
    print("=== PARTE A: ARBOL AVL DE PAQUETES ===")
    avl_inicial = ArbolAVL()
    for codigo in INVENTARIO_INICIAL:
        dest, prio = METADATOS_PAQUETES.get(codigo, ("", "tiempo"))
        avl_inicial.insertar(codigo, destino=dest, prioridad=prio, registrar=True)

    print("Rotaciones en inventario inicial:", avl_inicial.rotaciones)
    print("Preorden inicial:", avl_inicial.preorden())
    print("Inorden inicial:", avl_inicial.inorden())
    print("Postorden inicial:", avl_inicial.postorden())
    print("Por niveles inicial:", avl_inicial.por_niveles())
    print("Altura inicial:", avl_inicial.altura(), "| Hojas:", avl_inicial.contar_hojas())

    # Construye el AVL completo con inventario inicial + lote ordenado y registra rotaciones.
    avl_completo = construir_avl_logistico()
    print("\nRotaciones registradas (inventario + lote ordenado):")
    for evento, nodo_desb, fe, tipo_rot in avl_completo.rotaciones:
        print(f"  - {evento}: nodo {nodo_desb}, FE={fe}, {tipo_rot}")
    print("Altura tras lote ordenado:", avl_completo.altura())

    # Elimina 30 y luego 70 sobre el árbol con inventario inicial (o completo según prefieras reportar).
    avl_eliminaciones = construir_avl_logistico()
    rot_antes_elim = len(avl_eliminaciones.rotaciones)
    avl_eliminaciones.eliminar(30)
    print("\nTras eliminar 30 -> altura:", avl_eliminaciones.altura(), "inorden:", avl_eliminaciones.inorden())
    avl_eliminaciones.eliminar(70)
    print("Tras eliminar 70 -> altura:", avl_eliminaciones.altura(), "inorden:", avl_eliminaciones.inorden())
    print("Rotaciones durante eliminaciones:", avl_eliminaciones.rotaciones[rot_antes_elim:])

    # Experimento A5: n = 1000 y n = 5000 ordenados en BST simple vs AVL.
    print("\nExperimento BST vs AVL (datos ordenados):")
    for n in (1000, 5000):
        bst_raiz = None
        avl_exp = ArbolAVL()
        for x in range(1, n + 1):
            bst_raiz = insertar_bst_simple(bst_raiz, x)
            avl_exp.insertar(x, registrar=False)
        h_bst = altura_bst_simple(bst_raiz)
        _, comp_bst = buscar_mayor_bst_simple(bst_raiz)
        h_avl = avl_exp.altura()
        _, comp_avl = buscar_mayor_avl(avl_exp)
        log2_n = math.log2(n)
        print(
            f"  n={n} | log2(n)={log2_n:.2f} | "
            f"BST alt={h_bst}, comp={comp_bst} | "
            f"AVL alt={h_avl}, comp={comp_avl}"
        )

    print("\n=== PARTE B: GRAFO DIRIGIDO DE LA RED LOGISTICA ===")
    grafo = construir_grafo_red()
    print("\nMatriz de adyacencia de tiempos (minutos):")
    imprimir_matriz_tiempos(grafo)

    print("\nRecorridos desde D:")
    print("  BFS:", grafo.bfs("D"))
    print("  DFS recursivo:", grafo.dfs_recursivo("D"))
    print("  DFS iterativo:", grafo.dfs_iterativo("D"))

    print("\nDijkstra desde A por TIEMPO y por COSTO:")
    for destino in grafo.vertices:
        cam_t, tot_t = grafo.mejor_ruta("A", destino, criterio="tiempo")
        cam_c, tot_c = grafo.mejor_ruta("A", destino, criterio="costo")
        coincide = cam_t == cam_c
        print(
            f"  Destino {destino}: "
            f"Tiempo={tot_t} ({' -> '.join(cam_t) if cam_t else 'N/A'}) | "
            f"Costo={tot_c} ({' -> '.join(cam_c) if cam_c else 'N/A'}) | "
            f"Coincide camino={coincide}"
        )

    cam_directo_h, tot_directo_h = grafo.mejor_ruta("A", "H", criterio="tiempo")
    cam_parada_f, tot_parada_f = grafo.ruta_con_parada("A", "F", "H", criterio="tiempo")
    print("\nRuta con parada obligatoria A -> F -> H (tiempo):")
    print("  Sin restriccion A -> H:", " -> ".join(cam_directo_h), f"({tot_directo_h} min)")
    print("  Con parada en F:     ", " -> ".join(cam_parada_f), f"({tot_parada_f} min)")
    print("  Diferencia de tiempo:  ", tot_parada_f - tot_directo_h, "min")

    # Cierre de ruta C - D y prueba de rutas criticas de doble sentido.
    grafo_cd = construir_grafo_red()
    grafo_cd.cerrar_ruta("C", "D")
    cam_cd_af, tot_cd_af = grafo_cd.mejor_ruta("A", "F", criterio="tiempo")
    print("\nCerrando ruta C - D -> mejor ruta A a F por tiempo:", cam_cd_af, "Total:", tot_cd_af, "min")

    rutas_criticas = []
    for u, v, minutos, costo, doble in grafo.aristas_definidas:
        if doble:
            g_prueba = construir_grafo_red()
            g_prueba.cerrar_ruta(u, v)
            ok_alc, inalc = g_prueba.todos_alcanzables_desde("A")
            if not ok_alc:
                rutas_criticas.append(((u, v), inalc))
    print("Rutas criticas de doble sentido al cerrar:", rutas_criticas)

    mst, costo_mst = grafo.kruskal_doble_sentido(criterio="tiempo")
    print("\nKruskal MST (doble sentido, criterio tiempo):", mst, "| Costo total:", costo_mst, "min")

    print("\n=== PARTE C: INTEGRACION Y DESPACHO ===")
    avl_c = construir_avl_logistico()
    grafo_c = construir_grafo_red()
    print("\nDespacho normal desde A:")
    for cod in PAQUETES_CONSULTA:
        res = despachar(avl_c, grafo_c, cod, "A")
        print(" ", res["mensaje"])

    # Elimina el paquete 35 como entregado y comprueba que ya no se puede despachar.
    avl_c.eliminar(35)
    print("\nTras eliminar paquete 35 (entregado):")
    print(" ", despachar(avl_c, grafo_c, 35, "A")["mensaje"])

    # Repite despacho con la ruta C - D cerrada.
    avl_c2 = construir_avl_logistico()
    grafo_c2 = construir_grafo_red()
    grafo_c2.cerrar_ruta("C", "D")
    print("\nDespacho desde A con ruta C - D cerrada:")
    for cod in PAQUETES_CONSULTA[:7]:
        res = despachar(avl_c2, grafo_c2, cod, "A")
        print(" ", res["mensaje"])


if __name__ == "__main__":
    main()