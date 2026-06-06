# ============================================================
# tree.py — Árbol de derivación sintáctica
# Proyecto Final — PLN
# Universidad del Valle — Luz Carime Lucumí Hernández
# ============================================================

# Representación del árbol de derivación generado por el parser.
# Sigue la misma estructura vista en clase (arbol_desde_cero.py)
# pero sin dependencia de matplotlib para que funcione en
# cualquier entorno.

# ============================================================
# PARTE 1: Clase Nodo del árbol
# ============================================================

class Nodo:
    """Cada nodo del árbol tiene una etiqueta (símbolo gramatical)
    y una lista de hijos.

    Para nodos hoja (terminales), etiqueta guarda la palabra original
    y categoria guarda la categoría gramatical (V_AGREGAR, N, DET, ...).
    Para nodos no-terminales, etiqueta es el símbolo gramatical (SN, CMD...)."""

    def __init__(self, etiqueta, hijos=None, categoria=None):
        self.etiqueta = etiqueta
        self.hijos = hijos if hijos else []
        self.categoria = categoria

    def agregar_hijo(self, hijo):
        self.hijos.append(hijo)

    def es_hoja(self):
        return len(self.hijos) == 0

# ============================================================
# PARTE 2: Visualización del árbol en texto
# ============================================================

def mostrar_arbol(nodo, nivel=0, prefijo=""):
    """Imprime el árbol de derivación en formato texto con
    indentación para mostrar la jerarquía."""

    if nivel == 0:
        print(nodo.etiqueta)
    else:
        margen = "  " * (nivel - 1)
        conector = "└── " if nivel > 0 else ""
        print(f"{margen}{conector}{nodo.etiqueta}")

    if nodo.hijos:
        for i, hijo in enumerate(nodo.hijos):
            es_ultimo = (i == len(nodo.hijos) - 1)
            prefijo_hijo = ""
            if nivel > 0:
                prefijo_hijo = margen + ("    " if es_ultimo else "│   ")
            mostrar_arbol_hijo(hijo, nivel + 1, prefijo_hijo, es_ultimo)


def mostrar_arbol_hijo(nodo, nivel, prefijo, es_ultimo):
    if nivel == 1:
        conector = "└── " if es_ultimo else "├── "
        print(f"{prefijo}{conector}{nodo.etiqueta}")
    else:
        conector = "└── " if es_ultimo else "├── "
        print(f"{prefijo}{conector}{nodo.etiqueta}")

    if nodo.hijos:
        for i, hijo in enumerate(nodo.hijos):
            es_ultimo_hijo = (i == len(nodo.hijos) - 1)
            prefijo_nuevo = prefijo + ("    " if es_ultimo else "│   ")
            mostrar_arbol_hijo(hijo, nivel + 1, prefijo_nuevo, es_ultimo_hijo)


def arbol_a_texto(nodo, nivel=0):
    """Convierte el árbol a una representación en texto plano
    como la que se muestra en los ejemplos del proyecto:
    CMD → VERBO SN DESTINO → ..."""
    if nodo.es_hoja():
        return nodo.etiqueta

    partes = [arbol_a_texto(h) for h in nodo.hijos]
    return f"({nodo.etiqueta} {' '.join(partes)})"


def arbol_a_linea(nodo):
    """Formato compacto: CMD → VERBO SN DESTINO"""
    if nodo.es_hoja():
        return nodo.etiqueta

    hijos_str = []
    for h in nodo.hijos:
        if not h.es_hoja():
            hijos_str.append(h.etiqueta)
        else:
            hijos_str.append(h.etiqueta)

    return f"{nodo.etiqueta} → {' '.join(hijos_str)}"


# ============================================================
# PARTE 3: Recorrido del árbol
# ============================================================

def recorrer_preorden(nodo, resultado=None):
    """Recorre el árbol en preorden y retorna las etiquetas."""
    if resultado is None:
        resultado = []
    resultado.append(nodo.etiqueta)
    for h in nodo.hijos:
        recorrer_preorden(h, resultado)
    return resultado


def hojas_del_arbol(nodo):
    """Retorna solo los terminales (hojas) del árbol."""
    if nodo.es_hoja():
        return [nodo.etiqueta]
    hojas = []
    for h in nodo.hijos:
        hojas.extend(hojas_del_arbol(h))
    return hojas

# ============================================================
# PARTE 4: Prueba del árbol
# ============================================================

def probar_arbol():
    print("=== Prueba del Árbol de Derivación ===\n")

    # Construimos un árbol manual para probar
    raiz = Nodo("CMD")
    verbo = Nodo("V_AGREGAR")
    verbo.agregar_hijo(Nodo("agrega"))
    sn = Nodo("SN")
    det = Nodo("DET")
    det.agregar_hijo(Nodo("la"))
    n = Nodo("N")
    n.agregar_hijo(Nodo("tarea"))
    adj = Nodo("ADJ")
    adj.agregar_hijo(Nodo("urgente"))
    sn.agregar_hijo(det)
    sn.agregar_hijo(n)
    sn.agregar_hijo(adj)
    destino = Nodo("DESTINO")
    prep = Nodo("PREP")
    prep.agregar_hijo(Nodo("a"))
    det2 = Nodo("DET")
    det2.agregar_hijo(Nodo("mi"))
    n2 = Nodo("N")
    n2.agregar_hijo(Nodo("lista"))
    destino.agregar_hijo(prep)
    destino.agregar_hijo(det2)
    destino.agregar_hijo(n2)

    raiz.agregar_hijo(verbo)
    raiz.agregar_hijo(sn)
    raiz.agregar_hijo(destino)

    print("Formato árbol:")
    print(arbol_a_texto(raiz))
    print()
    print("Formato línea:")
    print(arbol_a_linea(raiz))


if __name__ == "__main__":
    probar_arbol()
