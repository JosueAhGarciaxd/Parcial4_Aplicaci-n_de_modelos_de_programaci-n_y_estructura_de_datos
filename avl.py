# Implementación de un árbol AVL para gestionar paquetes en un sistema logístico.
# Se importa deque porque permite sacar elementos del inicio de una fila de forma rápida en el recorrido por niveles.
from collections import deque

class NodoAVL:
    # Representa un paquete dentro del árbol y guarda su información básica junto con sus ramas y altura.
    def __init__(self, codigo, destino="", prioridad="tiempo"):
        self.codigo = codigo
        self.destino = destino
        self.prioridad = prioridad
        self.izq = None
        self.der = None
        self.altura = 0

class ArbolAVL:
    # Mantiene los paquetes ordenados y balanceados para buscarlos rápido sin que el árbol se cargue a un solo lado.
    def __init__(self):
        self.raiz = None
        # Guarda un historial de las rotaciones hechas para poder revisar cómo se reacomodó el árbol.
        self.rotaciones = []

    def altura_nodo(self, nodo):
        # Calcula qué tan profundo está un nodo contando pasos hacia abajo; si no existe devuelve -1.
        if nodo is None:
            return -1
        return nodo.altura

    def altura(self):
        return self.altura_nodo(self.raiz)

    def _actualizar_altura(self, nodo):
        # Recalcula la altura de un nodo tomando la mayor altura entre sus hijos y sumándole 1.
        if nodo is not None:
            nodo.altura = 1 + max(self.altura_nodo(nodo.izq), self.altura_nodo(nodo.der))

    def factor_equilibrio(self, nodo):
        # Mide qué tan inclinado está un nodo restando la altura derecha a la izquierda; lo ideal es que quede entre -1 y 1.
        if nodo is None:
            return 0
        return self.altura_nodo(nodo.izq) - self.altura_nodo(nodo.der)

    # Las siguientes funciones de rotación reacomodan nodos cuando un lado crece más que el otro,
    # moviendo punteros (izq y der) y actualizando alturas sin perder el orden del árbol.
    def _rotar_derecha(self, y):
        x = y.izq
        t2 = x.der
        x.der = y
        y.izq = t2
        self._actualizar_altura(y)
        self._actualizar_altura(x)
        return x

    def _rotar_izquierda(self, x):
        y = x.der
        t2 = y.izq
        y.izq = x
        x.der = t2
        self._actualizar_altura(x)
        self._actualizar_altura(y)
        return y

    def _rotar_izquierda_derecha(self, nodo):
        # Primero endereza el subárbol izquierdo con una rotación a la izquierda y luego rota a la derecha.
        nodo.izq = self._rotar_izquierda(nodo.izq)
        return self._rotar_derecha(nodo)

    def _rotar_derecha_izquierda(self, nodo):
        # Primero endereza el subárbol derecho con una rotación a la derecha y luego rota a la izquierda.
        nodo.der = self._rotar_derecha(nodo.der)
        return self._rotar_izquierda(nodo)

    def _balancear(self, nodo, registrar=True, clave_evento=""):
        # Revisa si un nodo se desbalanceó (factor mayor a 1 o menor a -1) y aplica la rotación adecuada.
        # Si registrar está activo, anota qué operación provocó el giro y qué rotación se usó.
        if nodo is None:
            return None

        self._actualizar_altura(nodo)
        fe = self.factor_equilibrio(nodo)

        if fe > 1:
            if self.factor_equilibrio(nodo.izq) >= 0:
                tipo = "Rotación simple derecha (LL)"
                nuevo = self._rotar_derecha(nodo)
            else:
                tipo = "Rotación doble izquierda-derecha (LR)"
                nuevo = self._rotar_izquierda_derecha(nodo)
            if registrar:
                self.rotaciones.append((clave_evento, nodo.codigo, fe, tipo))
            return nuevo

        if fe < -1:
            if self.factor_equilibrio(nodo.der) <= 0:
                tipo = "Rotación simple izquierda (RR)"
                nuevo = self._rotar_izquierda(nodo)
            else:
                tipo = "Rotación doble derecha-izquierda (RL)"
                nuevo = self._rotar_derecha_izquierda(nodo)
            if registrar:
                self.rotaciones.append((clave_evento, nodo.codigo, fe, tipo))
            return nuevo

        return nodo

    def insertar(self, codigo, destino="", prioridad="tiempo", registrar=True):
        # Agrega un paquete nuevo o actualiza uno existente, y deja el árbol balanceado.
        # Lo hace bajando recursivamente por izquierda o derecha según el código y llamando a _balancear al subir.
        evento = f"insertar({codigo})"
        self.raiz = self._insertar_rec(self.raiz, codigo, destino, prioridad, registrar, evento)

    def _insertar_rec(self, nodo, codigo, destino, prioridad, registrar, evento):
        if nodo is None:
            return NodoAVL(codigo, destino, prioridad)

        if codigo < nodo.codigo:
            nodo.izq = self._insertar_rec(nodo.izq, codigo, destino, prioridad, registrar, evento)
        elif codigo > nodo.codigo:
            nodo.der = self._insertar_rec(nodo.der, codigo, destino, prioridad, registrar, evento)
        else:
            # Si el código ya estaba en el árbol, solo actualiza destino o prioridad si se enviaron.
            if destino:
                nodo.destino = destino
            if prioridad:
                nodo.prioridad = prioridad
            return nodo

        return self._balancear(nodo, registrar=registrar, clave_evento=evento)

    def _minimo_nodo(self, nodo):
        # Avanza siempre a la izquierda para encontrar el código más pequeño dentro de una rama.
        actual = nodo
        while actual is not None and actual.izq is not None:
            actual = actual.izq
        return actual

    def eliminar(self, codigo, registrar=True):
        # Quita un paquete por su código y reacomoda el árbol para que siga balanceado.
        # Si el nodo tiene dos hijos, copia los datos del menor de su rama derecha y borra ese duplicado.
        evento = f"eliminar({codigo})"
        self.raiz, eliminado = self._eliminar_rec(self.raiz, codigo, registrar, evento)
        return eliminado

    def _eliminar_rec(self, nodo, codigo, registrar, evento):
        if nodo is None:
            return None, False

        eliminado = False
        if codigo < nodo.codigo:
            nodo.izq, eliminado = self._eliminar_rec(nodo.izq, codigo, registrar, evento)
        elif codigo > nodo.codigo:
            nodo.der, eliminado = self._eliminar_rec(nodo.der, codigo, registrar, evento)
        else:
            eliminado = True
            if nodo.izq is None:
                return nodo.der, True
            if nodo.der is None:
                return nodo.izq, True

            sucesor = self._minimo_nodo(nodo.der)
            nodo.codigo = sucesor.codigo
            nodo.destino = sucesor.destino
            nodo.prioridad = sucesor.prioridad
            nodo.der, _ = self._eliminar_rec(nodo.der, sucesor.codigo, registrar, evento)

        if nodo is None:
            return None, eliminado

        return self._balancear(nodo, registrar=registrar, clave_evento=evento), eliminado

    def buscar(self, codigo):
        # Busca un paquete comparando códigos desde la raíz y descartando la mitad del árbol en cada paso.
        # Regresa el nodo encontrado (o None) junto con cuántas comparaciones tomó.
        comparaciones = 0
        actual = self.raiz
        while actual is not None:
            comparaciones += 1
            if codigo == actual.codigo:
                return actual, comparaciones
            if codigo < actual.codigo:
                actual = actual.izq
            else:
                actual = actual.der
        return None, comparaciones

    # Los siguientes recorridos visitan todos los códigos del árbol en distinto orden según su propósito:
    # preorden (raíz antes que hijos), inorden (de menor a mayor) y postorden (hijos antes que raíz).
    def preorden(self):
        resultado = []
        self._preorden_rec(self.raiz, resultado)
        return resultado

    def _preorden_rec(self, nodo, resultado):
        if nodo is not None:
            resultado.append(nodo.codigo)
            self._preorden_rec(nodo.izq, resultado)
            self._preorden_rec(nodo.der, resultado)

    def inorden(self):
        resultado = []
        self._inorden_rec(self.raiz, resultado)
        return resultado

    def _inorden_rec(self, nodo, resultado):
        if nodo is not None:
            self._inorden_rec(nodo.izq, resultado)
            resultado.append(nodo.codigo)
            self._inorden_rec(nodo.der, resultado)

    def postorden(self):
        resultado = []
        self._postorden_rec(self.raiz, resultado)
        return resultado

    def _postorden_rec(self, nodo, resultado):
        if nodo is not None:
            self._postorden_rec(nodo.izq, resultado)
            self._postorden_rec(nodo.der, resultado)
            resultado.append(nodo.codigo)

    def por_niveles(self):
        # Recorre el árbol piso por piso (de arriba hacia abajo y de izquierda a derecha) usando una cola.
        if self.raiz is None:
            return []
        resultado = []
        cola = deque([self.raiz])
        while cola:
            actual = cola.popleft()
            resultado.append(actual.codigo)
            if actual.izq is not None:
                cola.append(actual.izq)
            if actual.der is not None:
                cola.append(actual.der)
        return resultado

    def contar_hojas(self):
        # Cuenta cuántos nodos finales (sin hijos a la izquierda ni a la derecha) tiene el árbol.
        return self._contar_hojas_rec(self.raiz)

    def _contar_hojas_rec(self, nodo):
        if nodo is None:
            return 0
        if nodo.izq is None and nodo.der is None:
            return 1
        return self._contar_hojas_rec(nodo.izq) + self._contar_hojas_rec(nodo.der)