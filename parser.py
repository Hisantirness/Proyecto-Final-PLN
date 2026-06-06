# ============================================================
# parser.py — Chart parser tipo Earley con árboles de derivación
# Proyecto Final — PLN
# Universidad del Valle — Luz Carime Lucumí Hernández
# ============================================================

# Implementación del algoritmo de Earley (chart parser) que
# reconoce oraciones según la CFG y genera todos los árboles
# de derivación posibles para detectar ambigüedad sintáctica.

from grammar import gramatica, simbolo_inicial, es_terminal, producciones_de

# ============================================================
# PARTE 1: Estado del parser (Earley item)
# ============================================================

class Estado:
    """Un estado (o item) de Earley representa una regla con un punto
    que indica cuánto se ha reconocido hasta ahora.

    El campo 'hijos' guarda los sub-estados que completaron cada
    símbolo del RHS, para poder reconstruir el árbol después.
    """

    def __init__(self, lhs, rhs, dot, inicio, hijos=None):
        self.lhs = lhs
        self.rhs = rhs
        self.dot = dot
        self.inicio = inicio
        self.hijos = hijos if hijos else []

    def completo(self):
        return self.dot >= len(self.rhs)

    def sig_simbolo(self):
        if self.dot < len(self.rhs):
            return self.rhs[self.dot]
        return None

    def clave(self):
        return (self.lhs, tuple(self.rhs), self.dot, self.inicio)

    def __repr__(self):
        rhs_con_punto = (
            self.rhs[:self.dot] + ["."] + self.rhs[self.dot:]
        )
        return f"{self.lhs} -> {' '.join(rhs_con_punto)}  [{self.inicio}]"

# ============================================================
# PARTE 2: Palabras originales para los árboles
# ============================================================

# Guardamos las palabras originales para usarlas en los árboles
# en lugar de solo las categorías gramaticales.
palabras_originales_global = []

def establecer_palabras(palabras):
    global palabras_originales_global
    palabras_originales_global = palabras

def palabra_en_posicion(pos):
    if pos < len(palabras_originales_global):
        return palabras_originales_global[pos]
    return f"@{pos}"

# ============================================================
# PARTE 3: Chart con soporte para múltiples variantes
# ============================================================

# Cada entrada del chart es un diccionario que mapea
# (clave) -> [lista de estados con distintas derivaciones]
# Esto permite que un mismo estado tenga múltiples hijos
# (diferentes árboles) para capturar la ambigüedad.

class Chart:
    def __init__(self, n):
        self.celdas = [{} for _ in range(n + 1)]

    def agregar(self, estado, i):
        """Agrega un estado a la celda i del chart.
        Si ya existe un estado con la misma clave, agrega
        esta variante (con sus hijos) a la lista."""
        c = estado.clave()
        if c in self.celdas[i]:
            # Ya existe un estado con esta clave. Solo agregamos
            # si los hijos son diferentes (nueva variante de parseo)
            variantes = self.celdas[i][c]
            hijos_existentes = [tuple((v.lhs, tuple(v.rhs), v.dot, v.inicio)
                                      for v in e.hijos) for e in variantes]
            hijos_nuevos = tuple((h.lhs, tuple(h.rhs), h.dot, h.inicio)
                                 for h in estado.hijos)
            if hijos_nuevos not in hijos_existentes:
                variantes.append(estado)
                return True
            return False
        else:
            self.celdas[i][c] = [estado]
            return True

    def contiene_clave(self, estado, i):
        """Verifica si ya existe un estado con esta clave en la celda i."""
        return estado.clave() in self.celdas[i]

    def todos(self, i):
        """Itera sobre todos los estados (incluyendo variantes) en la celda i."""
        for lista in self.celdas[i].values():
            yield from lista

    def todos_sin_variantes(self, i):
        """Itera sobre solo la primera variante de cada estado en la celda i."""
        for lista in self.celdas[i].values():
            yield lista[0]

# ============================================================
# PARTE 3: Algoritmo de Earley con Chart
# ============================================================

def earley_parsear(tokens, gramatica, inicio):
    """Ejecuta el algoritmo de Earley sobre una lista de tokens.
    Retorna el chart con todas las variantes de parseo."""

    n = len(tokens)
    chart = Chart(n)

    # Inicialización: agregamos todas las producciones del símbolo inicial
    for rhs in producciones_de(inicio):
        chart.agregar(Estado(inicio, rhs, 0, 0), 0)

    i = 0
    while i <= n:
        agenda = list(chart.todos(i))
        while agenda:
            estado = agenda.pop(0)

            if estado.completo():
                completar(estado, i, chart, agenda)
            else:
                sig = estado.sig_simbolo()
                if es_terminal(sig):
                    scan(estado, i, tokens, chart, agenda)
                else:
                    predecir(estado, i, chart, agenda, gramatica)

        i += 1

    return chart


def predecir(estado, i, chart, agenda, gramatica):
    """Agrega todas las producciones del no-terminal que sigue al punto."""
    sig = estado.sig_simbolo()
    for rhs in producciones_de(sig):
        nuevo = Estado(sig, rhs, 0, i)
        if chart.agregar(nuevo, i):
            agenda.append(nuevo)


def scan(estado, i, tokens, chart, agenda):
    """Verifica si el terminal después del punto coincide con el token actual."""
    if i < len(tokens) and estado.sig_simbolo() == tokens[i]:
        palabra = palabra_en_posicion(i)
        token_state = Estado(tokens[i], [palabra], 0, i)
        nuevos_hijos = list(estado.hijos) + [token_state]
        nuevo = Estado(estado.lhs, estado.rhs, estado.dot + 1,
                       estado.inicio, nuevos_hijos)
        chart.agregar(nuevo, i + 1)


def completar(estado, i, chart, agenda):
    """Busca estados que tenían pendiente este no-terminal y avanza su punto."""
    for otro in list(chart.todos(estado.inicio)):
        if otro.sig_simbolo() == estado.lhs and not otro.completo():
            nuevos_hijos = list(otro.hijos) + [estado]
            nuevo = Estado(otro.lhs, otro.rhs, otro.dot + 1,
                           otro.inicio, nuevos_hijos)
            if chart.agregar(nuevo, i):
                agenda.append(nuevo)

# ============================================================
# PARTE 4: Extracción de árboles desde el chart
# ============================================================

def extraer_arboles(chart, n, inicio):
    """Extrae todos los árboles de derivación válidos desde el chart."""
    arboles = []

    for estado in chart.todos(n):
        if estado.lhs == inicio and estado.completo() and estado.inicio == 0:
            arbol = construir_arbol(estado)
            if arbol is not None:
                arboles.append(arbol)

    return arboles


def construir_arbol(estado):
    """Convierte un estado completo de Earley en un árbol de derivación."""

    if not estado.hijos:
        return None

    from tree import Nodo
    nodo = Nodo(estado.lhs)

    no_terminales = set(gramatica.keys())

    for hijo_estado in estado.hijos:
        if hijo_estado.lhs in no_terminales:
            # Es un no-terminal
            sub_arbol = construir_arbol(hijo_estado)
            if sub_arbol is not None:
                nodo.agregar_hijo(sub_arbol)
        elif hijo_estado.rhs:
            # Terminal con palabra original
            # Guardamos la categoría (lhs) para la visualización estructural
            nodo.agregar_hijo(Nodo(hijo_estado.rhs[0], categoria=hijo_estado.lhs))
        else:
            # Terminal sin palabra (solo categoría)
            nodo.agregar_hijo(Nodo(hijo_estado.lhs))

    return nodo

# ============================================================
# PARTE 5: Función principal de parseo
# ============================================================

def parsear(tokens, palabras_originales, gramatica, inicio="CMD"):
    """Función principal: ejecuta Earley y extrae los árboles."""
    establecer_palabras(palabras_originales)
    n = len(tokens)
    chart = earley_parsear(tokens, gramatica, inicio)
    arboles = extraer_arboles(chart, n, inicio)
    return arboles

# ============================================================
# PARTE 6: Pruebas
# ============================================================

def probar_parser():
    from tokenizer import tokenizar
    from tree import arbol_a_texto

    oraciones = [
        "agrega comprar leche a mi lista",
        "elimina comprar leche de mi lista",
        "recuérdame estudiar PLN el lunes",
        "lista mis tareas pendientes",
        "agrega la tarea urgente mañana",
        "leche comprar mañana recuérdame",
    ]

    print("=== Pruebas del Parser (Earley) ===")
    print()
    for oracion in oraciones:
        resultado, valido = tokenizar(oracion)
        if not valido:
            print(f"'{oracion}'")
            print("  -> Tokenizacion invalida\n")
            continue

        categorias = [cat for _, cat in resultado]
        palabras = [palabra for palabra, _ in resultado]
        arboles = parsear(categorias, palabras, gramatica)

        if not arboles:
            print(f"'{oracion}'")
            print("  -> No se encontro parse valido\n")
        else:
            print(f"'{oracion}'")
            print(f"  -> {len(arboles)} arbol(es) encontrado(s)")
            for idx, arbol in enumerate(arboles):
                print(f"\n  Arbol {idx + 1}:")
                print(arbol_a_texto(arbol))
            print()


if __name__ == "__main__":
    probar_parser()
