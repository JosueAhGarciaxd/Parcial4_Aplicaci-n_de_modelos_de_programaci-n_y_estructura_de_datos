# Usa el módulo unittest de Python para comprobar automáticamente que el árbol, el grafo y el despacho funcionan bien.
import unittest
from avl import ArbolAVL
from grafo import GrafoLogistico
from despacho import (
    construir_avl_logistico,
    construir_grafo_red,
    despachar,
)

class PruebasRedLogistica(unittest.TestCase):
    # Se ejecuta antes de cada prueba para crear un árbol y un grafo limpios desde cero, evitando que una prueba afecte a otra.
    def setUp(self):
        self.avl = construir_avl_logistico()
        self.grafo = construir_grafo_red()

    # Las siguientes cuatro pruebas (test_01 a test_04) insertan valores en secuencias que provocan desbalance
    # y verifican que las cuatro rotaciones del AVL dejen el 20 como raíz y con el orden esperado.
    def test_01_rotacion_simple_izquierda(self):
        arbol = ArbolAVL()
        for x in [10, 20, 30]:
            arbol.insertar(x)
        self.assertEqual(arbol.raiz.codigo, 20)
        self.assertEqual(arbol.inorden(), [10, 20, 30])

    def test_02_rotacion_simple_derecha(self):
        arbol = ArbolAVL()
        for x in [30, 20, 10]:
            arbol.insertar(x)
        self.assertEqual(arbol.raiz.codigo, 20)
        self.assertEqual(arbol.inorden(), [10, 20, 30])

    def test_03_rotacion_doble_izquierda_derecha(self):
        arbol = ArbolAVL()
        for x in [30, 10, 20]:
            arbol.insertar(x)
        self.assertEqual(arbol.raiz.codigo, 20)
        self.assertEqual(arbol.raiz.izq.codigo, 10)
        self.assertEqual(arbol.raiz.der.codigo, 30)

    def test_04_rotacion_doble_derecha_izquierda(self):
        arbol = ArbolAVL()
        for x in [10, 30, 20]:
            arbol.insertar(x)
        self.assertEqual(arbol.raiz.codigo, 20)
        self.assertEqual(arbol.raiz.izq.codigo, 10)
        self.assertEqual(arbol.raiz.der.codigo, 30)

    def test_05_eliminacion_dos_hijos_sucesor_inorden(self):
        # Prueba borrar un nodo con dos hijos (30) y confirma que desaparece, el orden se mantiene y la raíz sigue balanceada.
        eliminado = self.avl.eliminar(30)
        self.assertTrue(eliminado)
        self.assertNotIn(30, self.avl.inorden())
        self.assertEqual(self.avl.inorden(), sorted(self.avl.inorden()))
        self.assertLessEqual(abs(self.avl.factor_equilibrio(self.avl.raiz)), 1)

    def test_06_buscar_codigo_inexistente_999(self):
        # Verifica que al buscar un código que no existe devuelve None pero sí registra las comparaciones hechas.
        nodo, comps = self.avl.buscar(999)
        self.assertIsNone(nodo)
        self.assertGreater(comps, 0)

    def test_07_recorridos_bfs_y_dfs_desde_d(self):
        # Comprueba que BFS y ambas versiones de DFS inician en "D" y que DFS recursivo e iterativo siguen el mismo orden.
        bfs_res = self.grafo.bfs("D")
        dfs_rec = self.grafo.dfs_recursivo("D")
        dfs_ite = self.grafo.dfs_iterativo("D")
        self.assertEqual(bfs_res[0], "D")
        self.assertEqual(dfs_rec[0], "D")
        self.assertEqual(dfs_ite[0], "D")
        self.assertEqual(dfs_rec, dfs_ite)

    # Las pruebas test_08 a test_11 revisan el cálculo de rutas en el grafo: ruta más rápida, más económica,
    # con escala obligatoria y cómo responde al cerrar un tramo de la red.
    def test_08_dijkstra_criterio_tiempo(self):
        camino, total = self.grafo.mejor_ruta("A", "C", criterio="tiempo")
        self.assertEqual(camino, ["A", "C"])
        self.assertEqual(total, 2)

    def test_09_dijkstra_criterio_costo(self):
        camino, total = self.grafo.mejor_ruta("A", "H", criterio="costo")
        self.assertIsNotNone(camino)
        self.assertEqual(camino[0], "A")
        self.assertEqual(camino[-1], "H")
        self.assertGreater(total, 0)

    def test_10_ruta_con_parada_obligatoria(self):
        camino, total = self.grafo.ruta_con_parada("A", "F", "H", criterio="tiempo")
        self.assertIsNotNone(camino)
        self.assertIn("F", camino)
        self.assertEqual(camino[0], "A")
        self.assertEqual(camino[-1], "H")

    def test_11_cierre_de_ruta_c_d(self):
        cerrada = self.grafo.cerrar_ruta("C", "D")
        self.assertTrue(cerrada)
        camino, total = self.grafo.mejor_ruta("A", "F", criterio="tiempo")
        self.assertIsNotNone(camino)
        self.assertGreater(total, 0)

    def test_12_kruskal_mst_doble_sentido(self):
        # Solo los 7 nodos A..G tienen rutas de doble sentido, por lo que el MST tiene 6 aristas y no incluye a H.
        mst, costo = self.grafo.kruskal_doble_sentido(criterio="tiempo")
        self.assertEqual(len(mst), 6)
        self.assertFalse(any("H" in (u, v) for u, v, _ in mst))
        self.assertGreater(costo, 0)

    def test_13_despacho_y_eliminacion_entregado(self):
        # Simula despachar el paquete 35, luego quitarlo del inventario y verificar que ya no se puede volver a despachar.
        res_ok = despachar(self.avl, self.grafo, 35, "A")
        self.assertTrue(res_ok["ok"])
        self.avl.eliminar(35)
        res_borrado = despachar(self.avl, self.grafo, 35, "A")
        self.assertFalse(res_borrado["ok"])

    def test_14_entradas_invalidas_controladas(self):
        # Verifica que pasar un código de texto o un origen inexistente devuelve ok=False en lugar de romper el programa.
        res_str = despachar(self.avl, self.grafo, "abc", "A")
        res_origen = despachar(self.avl, self.grafo, 35, "Z")
        self.assertFalse(res_str["ok"])
        self.assertFalse(res_origen["ok"])


# Permite ejecutar todas las pruebas directamente corriendo este archivo con detalle en consola (verbosity=2).
if __name__ == "__main__":
    unittest.main(verbosity=2)