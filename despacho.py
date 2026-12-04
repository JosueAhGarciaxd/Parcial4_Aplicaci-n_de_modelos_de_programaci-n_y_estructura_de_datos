# Importa las dos estructuras principales del sistema: el árbol AVL para paquetes y el grafo para rutas.
from avl import ArbolAVL
from grafo import GrafoLogistico

# Datos de prueba: códigos iniciales, un lote ya ordenado (útil para ver cómo se balancea el AVL),
# información extra de algunos paquetes (destino y prioridad) y códigos que luego se consultarán.
INVENTARIO_INICIAL = [50, 30, 70, 20, 40, 60, 80, 35, 45, 65]
LOTE_ORDENADO = [85, 90, 95, 100, 110]

METADATOS_PAQUETES = {
    35: ("F", "tiempo"),
    65: ("H", "costo"),
    45: ("G", "tiempo"),
    90: ("H", "tiempo"),
    100: ("G", "costo"),
    20: ("E", "costo"),
    110: ("D", "tiempo"),
}

PAQUETES_CONSULTA = [35, 65, 45, 90, 100, 20, 110, 999]

def construir_grafo_red():
    # Crea el mapa de conexiones logísticas con los nodos (A-H) y carga todas las rutas.
    # Cada tupla define origen, destino, minutos, costo y si la ruta es de ida y vuelta (doble).
    vertices = ["A", "B", "C", "D", "E", "F", "G", "H"]
    g = GrafoLogistico(vertices)
    rutas = [
        ("A", "B", 4, 6, True),
        ("A", "C", 2, 5, True),
        ("B", "C", 1, 2, True),
        ("B", "D", 5, 9, True),
        ("C", "D", 8, 7, True),
        ("C", "E", 10, 15, True),
        ("D", "E", 2, 3, True),
        ("D", "F", 6, 8, True),
        ("E", "F", 3, 4, True),
        ("E", "G", 7, 10, True),
        ("F", "G", 4, 6, True),
        ("G", "H", 2, 3, False),
        ("H", "D", 3, 4, False),
        ("H", "A", 12, 14, False),
    ]
    for u, v, minutos, costo, doble in rutas:
        g.agregar_ruta(u, v, minutos, costo, doble_sentido=doble)
    return g

def construir_avl_logistico():
    # Llena un árbol AVL con el inventario inicial y luego con el lote ordenado.
    # Para cada código busca si tiene destino y prioridad definidos; si no, usa valores por defecto.
    avl = ArbolAVL()
    for codigo in INVENTARIO_INICIAL:
        dest, prio = METADATOS_PAQUETES.get(codigo, ("", "tiempo"))
        avl.insertar(codigo, destino=dest, prioridad=prio, registrar=True)
    for codigo in LOTE_ORDENADO:
        dest, prio = METADATOS_PAQUETES.get(codigo, ("", "tiempo"))
        avl.insertar(codigo, destino=dest, prioridad=prio, registrar=True)
    return avl

def despachar(avl, grafo, codigo, origen="A"):
    # Coordina el despacho de un paquete: primero revisa que los datos sean válidos,
    # luego busca el paquete en el AVL y finalmente calcula la mejor ruta en el grafo según su prioridad.
    if not isinstance(codigo, int) or isinstance(codigo, bool):
        return {"ok": False, "codigo": codigo, "mensaje": "Entrada inválida: el código debe ser un número entero."}
    if origen not in grafo.adyacencia:
        return {"ok": False, "codigo": codigo, "mensaje": f"Origen inválido: '{origen}' no existe en la red."}

    # Busca el paquete y anota cuántas comparaciones hizo el árbol para encontrarlo.
    nodo, comparaciones = avl.buscar(codigo)
    if nodo is None:
        return {
            "ok": False,
            "codigo": codigo,
            "comparaciones": comparaciones,
            "mensaje": f"Código {codigo} no encontrado en el inventario (comparaciones AVL: {comparaciones}).",
        }

    # Usa la prioridad del paquete ("tiempo" o "costo") para pedir al grafo el camino óptimo.
    criterio = nodo.prioridad if nodo.prioridad in ("tiempo", "costo") else "tiempo"
    camino, total = grafo.mejor_ruta(origen, nodo.destino, criterio=criterio)

    if camino is None:
        return {
            "ok": False,
            "codigo": codigo,
            "destino": nodo.destino,
            "prioridad": criterio,
            "comparaciones": comparaciones,
            "mensaje": f"Destino '{nodo.destino}' inalcanzable desde '{origen}' bajo el estado actual de rutas.",
        }

    # Devuelve un diccionario con el resultado listo para mostrar o procesar en el sistema.
    unidad = "min" if criterio == "tiempo" else "USD"
    return {
        "ok": True,
        "codigo": codigo,
        "origen": origen,
        "destino": nodo.destino,
        "prioridad": criterio,
        "camino": camino,
        "total": total,
        "unidad": unidad,
        "comparaciones": comparaciones,
        "mensaje": f"Paquete {codigo} -> {nodo.destino} [{criterio}]: {' -> '.join(camino)} | Total: {total} {unidad} | Comp. AVL: {comparaciones}",
    }