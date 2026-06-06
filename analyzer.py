# ============================================================
# analyzer.py — Extracción de intención y detección de ambigüedad
# Proyecto Final — PLN
# Universidad del Valle — Luz Carime Lucumí Hernández
# ============================================================

# Este módulo toma los árboles de derivación generados por el
# parser y extrae la intención del comando: qué acción realizar,
# sobre qué tarea, con qué modificadores (tiempo, destino, filtro).
# También detecta si hay ambigüedad (múltiples árboles).

from tokenizer import tokenizar
from parser import parsear
from grammar import gramatica
from tree import arbol_a_texto

# ============================================================
# PARTE 1: Extraer palabras de un árbol
# ============================================================

def extraer_palabras(nodo):
    """Recorre el árbol y retorna las palabras (hojas) en orden."""
    if nodo.es_hoja():
        return [nodo.etiqueta]
    palabras = []
    for h in nodo.hijos:
        palabras.extend(extraer_palabras(h))
    return palabras


def buscar_nodo_por_etiqueta(nodo, etiqueta):
    """Busca el primer hijo directo de un nodo que tenga la etiqueta dada."""
    for h in nodo.hijos:
        if h.etiqueta == etiqueta:
            return h
    return None


def todos_los_hijos_con_etiqueta(nodo, etiqueta):
    """Retorna todos los hijos directos con la etiqueta dada."""
    return [h for h in nodo.hijos if h.etiqueta == etiqueta]


# ============================================================
# PARTE 2: Extraer la intención de un árbol
# ============================================================

def extraer_intencion_de_arbol(arbol):
    """Extrae la información semántica de un árbol de derivación.
    Retorna un diccionario con acción, tarea, tiempo, destino, etc."""

    info = {
        "accion": None,
        "tarea": None,
        "tiempo": None,
        "destino": None,
        "filtro": None,
    }

    # Buscamos el verbo (primer hijo del CMD — es un terminal con la palabra)
    if arbol.hijos:
        primer_hijo = arbol.hijos[0]
        if primer_hijo and primer_hijo.es_hoja():
            verbo = primer_hijo.etiqueta
            # Mapeamos el verbo a la acción
            if verbo in ["agrega", "agregar", "anade", "añade"]:
                info["accion"] = "agregar"
            elif verbo in ["elimina", "eliminar", "borra", "quita"]:
                info["accion"] = "eliminar"
            elif verbo in ["recuerda", "recordar", "recuerdame", "recuérdame"]:
                info["accion"] = "recordar"
            elif verbo in ["lista", "listar", "muestra", "mostrar"]:
                info["accion"] = "listar"

    # Buscamos el SN (sintagma nominal = la tarea)
    sn_nodo = buscar_nodo_por_etiqueta(arbol, "SN")
    if sn_nodo:
        palabras_tarea = extraer_palabras(sn_nodo)
        info["tarea"] = " ".join(palabras_tarea)

    # Buscamos el destino
    dest_nodo = buscar_nodo_por_etiqueta(arbol, "DESTINO")
    if dest_nodo:
        palabras_dest = extraer_palabras(dest_nodo)
        if len(palabras_dest) >= 2:
            # El destino tiene preposición + ... ej: "a mi lista" → "lista"
            info["destino"] = palabras_dest[-1]
        elif palabras_dest:
            info["destino"] = palabras_dest[0]

    # Buscamos el tiempo
    tiempo_nodo = buscar_nodo_por_etiqueta(arbol, "FTIEMPO")
    if tiempo_nodo:
        palabras_tiempo = extraer_palabras(tiempo_nodo)
        info["tiempo"] = " ".join(palabras_tiempo)

    # Buscamos adjetivos (filtro para listar)
    adjs = []
    for h in arbol.hijos:
        if h.etiqueta == "SN":
            for sub in h.hijos:
                if sub.etiqueta == "ADJ" or "pendiente" in sub.etiqueta.lower():
                    adjs.append(sub.etiqueta)

    if adjs:
        info["filtro"] = " ".join(adjs)

    return info


# ============================================================
# PARTE 3: Reconstruir árbol como texto tipo "CMD → VERBO SN DESTINO"
# ============================================================

def arbol_a_formato_linea(nodo):
    """Convierte el árbol a formato compacto:
    CMD → VERBO SN DESTINO → agregar + (comprar leche) + (a mi lista)"""
    if nodo.es_hoja():
        return nodo.etiqueta

    # Para el primer nivel (CMD), mostramos estructura + contenido
    hijos_texto = []
    for h in nodo.hijos:
        if h.es_hoja():
            hijos_texto.append(h.etiqueta)
        else:
            hijos_texto.append(h.etiqueta)

    return f"{nodo.etiqueta} → {' '.join(hijos_texto)}"


def arbol_a_formato_detallado(nodo):
    """Formato detallado con estructura gramatical y contenido semántico:
    Retorna (estructura, contenido) donde:
      estructura = "CMD VERBO SN DESTINO"
      contenido  = "agrega (comprar leche) (a mi lista)" """

    if nodo.es_hoja():
        if nodo.categoria:
            return nodo.categoria, nodo.etiqueta
        return nodo.etiqueta, nodo.etiqueta

    partes_estructurales = []
    partes_contenido = []

    for h in nodo.hijos:
        if h.es_hoja():
            # Hoja: mostrar categoría (si tiene) y palabra
            if h.categoria:
                partes_estructurales.append(h.categoria)
            else:
                partes_estructurales.append(h.etiqueta)
            partes_contenido.append(h.etiqueta)
        else:
            # Subárbol: mostrar su categoría y contenido entre paréntesis
            sub_estructural, sub_contenido = arbol_a_formato_detallado(h)
            partes_estructurales.append(h.etiqueta)
            contenido_palabras = extraer_palabras(h)
            if contenido_palabras:
                partes_contenido.append(f"({' '.join(contenido_palabras)})")
            else:
                partes_contenido.append(h.etiqueta)

    return " ".join(partes_estructurales), " ".join(partes_contenido)


# ============================================================
# PARTE 4: Función principal de análisis
# ============================================================

def analizar(oracion):
    """Función principal: tokeniza, parsea y analiza un comando.
    Retorna un string con el resultado formateado."""

    resultado = []

    # 1. Tokenizar
    tokens_categorias, valido = tokenizar(oracion)

    if not valido:
        resultado.append("Comando invalido.")
        resultado.append("Error sintactico: la estructura del comando no es valida.")
        categorias = [f"'{tok}'={cat}" for tok, cat in tokens_categorias]
        resultado.append(f"Tokens reconocidos: {', '.join(categorias)}")
        return "\n".join(resultado)

    # Separar palabras y categorías
    categorias = [cat for _, cat in tokens_categorias]
    palabras = [palabra for palabra, _ in tokens_categorias]

    # 2. Parsear
    arboles = parsear(categorias, palabras, gramatica)

    if not arboles:
        resultado.append("Comando invalido.")
        resultado.append("Error sintactico: no se encontro un arbol de derivacion valido.")
        return "\n".join(resultado)

    # 3. Analizar
    if len(arboles) == 1:
        resultado.append("Comando valido.")
        arbol = arboles[0]

        # Mostrar árbol: estructura + contenido
        estructural, contenido = arbol_a_formato_detallado(arbol)
        resultado.append(f"Arbol: CMD -> {estructural} -> {contenido}")

        # Extraer intención
        info = extraer_intencion_de_arbol(arbol)
        partes_intencion = []
        if info["accion"]:
            partes_intencion.append(f"Accion: {info['accion']}")
        if info["tarea"]:
            partes_intencion.append(f"Tarea: {info['tarea']}")
        if info["destino"]:
            partes_intencion.append(f"Destino: {info['destino']}")
        if info["tiempo"]:
            partes_intencion.append(f"Tiempo: {info['tiempo']}")
        if info["filtro"]:
            partes_intencion.append(f"Filtro: {info['filtro']}")

        resultado.append(" | ".join(partes_intencion))
        resultado.append("Sin ambiguedad detectada.")

    else:
        resultado.append(f"Comando valido. Ambiguedad detectada: {len(arboles)} arboles posibles.")
        for idx, arbol in enumerate(arboles, 1):
            resultado.append(f"")
            resultado.append(f"Interpretacion {idx}:")

            estructural, contenido = arbol_a_formato_detallado(arbol)
            resultado.append(f"  Arbol: CMD -> {estructural} -> {contenido}")

            info = extraer_intencion_de_arbol(arbol)
            partes = []
            if info["accion"]:
                partes.append(f"Accion: {info['accion']}")
            if info["tarea"]:
                partes.append(f"Tarea: {info['tarea']}")
            if info["destino"]:
                partes.append(f"Destino: {info['destino']}")
            if info["tiempo"]:
                partes.append(f"Tiempo: {info['tiempo']}")
            if info["filtro"]:
                partes.append(f"Filtro: {info['filtro']}")

            if partes:
                resultado.append("  " + " | ".join(partes))

    return "\n".join(resultado)





# ============================================================
# PARTE 5: Pruebas
# ============================================================

def probar_analyzer():
    oraciones = [
        "agrega comprar leche a mi lista",
        "elimina comprar leche de mi lista",
        "recuérdame estudiar PLN el lunes",
        "lista mis tareas pendientes",
        "agrega la tarea urgente mañana",
        "leche comprar mañana recuérdame",
        "lista tareas",
        "recuerda comprar pan mañana",
    ]

    print("=== Pruebas del Analyzer ===\n")
    for oracion in oraciones:
        print(f"Entrada: '{oracion}'")
        print(analizar(oracion))
        print()
        print("-" * 50)
        print()


if __name__ == "__main__":
    probar_analyzer()
