# ============================================================
# tokenizer.py — DFA para tokenizar comandos en español
# Proyecto Final — PLN
# Universidad del Valle — Luz Carime Lucumí Hernández
# ============================================================

# El DFA (Autómata Finito Determinista) recorre la oración
# palabra por palabra y va clasificando cada token según
# su categoría gramatical dentro del dominio de comandos
# de tareas.

import re

# ============================================================
# PARTE 1: Léxico del dominio
# ============================================================

# El léxico asigna una o más categorías posibles a cada palabra.
# Se usa un diccionario con listas porque hay palabras como
# 'mañana' que pueden ser tiempo o sustantivo.

lexico = {
    # Verbos de comando — categoría principal del sistema
    "agrega":      ["V_AGREGAR"],
    "agregar":     ["V_AGREGAR"],
    "añade":       ["V_AGREGAR"],
    "anade":       ["V_AGREGAR"],
    "añadir":      ["V_AGREGAR"],
    "anadir":      ["V_AGREGAR"],
    "pon":         ["V_AGREGAR"],
    "poner":       ["V_AGREGAR"],
    "elimina":     ["V_ELIMINAR"],
    "eliminar":    ["V_ELIMINAR"],
    "borra":       ["V_ELIMINAR"],
    "borrar":      ["V_ELIMINAR"],
    "quita":       ["V_ELIMINAR"],
    "quitar":      ["V_ELIMINAR"],
    "saca":        ["V_ELIMINAR"],
    "sacar":       ["V_ELIMINAR"],
    "remueve":     ["V_ELIMINAR"],
    "recuerda":    ["V_RECORDAR"],
    "recordar":    ["V_RECORDAR"],
    "recuérdame":  ["V_RECORDAR"],
    "recuerdame":  ["V_RECORDAR"],
    "lista":       ["V_LISTAR", "N"],
    "listar":      ["V_LISTAR"],
    "muestra":     ["V_LISTAR"],
    "mostrar":     ["V_LISTAR"],
    "ver":         ["V_LISTAR"],
    "consulta":    ["V_LISTAR"],
    "consultar":   ["V_LISTAR"],

    # Determinantes
    "el":          ["DET"],
    "la":          ["DET"],
    "los":         ["DET"],
    "las":         ["DET"],
    "un":          ["DET"],
    "una":         ["DET"],
    "mi":          ["DET"],
    "tu":          ["DET"],
    "su":          ["DET"],
    "mis":         ["DET"],
    "tus":         ["DET"],
    "sus":         ["DET"],

    # Preposiciones
    "a":           ["PREP"],
    "de":          ["PREP"],
    "en":          ["PREP"],
    "para":        ["PREP"],
    "por":         ["PREP"],
    "con":         ["PREP"],

    # Palabras de tiempo
    "mañana":      ["TIEMPO", "N"],
    "manana":      ["TIEMPO", "N"],
    "hoy":         ["TIEMPO"],
    "tarde":       ["TIEMPO", "N"],
    "noche":       ["TIEMPO", "N"],
    "ahora":       ["TIEMPO"],
    "despues":     ["TIEMPO"],
    "después":     ["TIEMPO"],
    "luego":       ["TIEMPO"],
    "pronto":      ["TIEMPO"],
    "temprano":    ["TIEMPO"],
    "ayer":        ["TIEMPO"],
    "lunes":       ["TIEMPO", "N"],
    "martes":      ["TIEMPO", "N"],
    "miercoles":   ["TIEMPO", "N"],
    "miércoles":   ["TIEMPO", "N"],
    "jueves":      ["TIEMPO", "N"],
    "viernes":     ["TIEMPO", "N"],
    "sabado":      ["TIEMPO", "N"],
    "sábado":      ["TIEMPO", "N"],
    "domingo":     ["TIEMPO", "N"],

    # Adjetivos comunes para el dominio
    "urgente":     ["ADJ"],
    "importante":  ["ADJ"],
    "pendiente":   ["ADJ", "N"],
    "pendientes":  ["ADJ", "N"],
    "personal":    ["ADJ"],
    "personales":  ["ADJ"],
    "semanal":     ["ADJ"],
    "semanales":   ["ADJ"],
    "diaria":      ["ADJ"],
    "diarias":     ["ADJ"],

    # Palabras de tiempo adicionales
    "semana":      ["N", "TIEMPO"],
    "semanas":     ["N", "TIEMPO"],
    "mes":         ["N", "TIEMPO"],
    "meses":       ["N", "TIEMPO"],
    "ano":         ["N", "TIEMPO"],
    "año":         ["N", "TIEMPO"],

    # Sustantivos del dominio
    "tarea":       ["N"],
    "tareas":      ["N"],
    "listas":      ["N"],
    "recordatorio":["N"],
    "recordatorios":["N"],
    "compra":      ["N"],
    "compras":     ["N"],
    "proyecto":    ["N"],
    "proyectos":   ["N"],
    "trabajo":     ["N"],
    "trabajos":    ["N"],
    "examen":      ["N"],
    "examenes":    ["N"],
    "prueba":      ["N"],
    "pruebas":     ["N"],
    "cita":        ["N"],
    "citas":       ["N"],
    "reunion":     ["N"],
    "reuniones":   ["N"],
    "idea":        ["N"],
    "ideas":       ["N"],
    "clase":       ["N"],
    "clases":      ["N"],
}

# ============================================================
# PARTE 2: Funciones de consulta al léxico
# ============================================================

def categorias(palabra):
    """Retorna la lista de categorías posibles para una palabra.
    Si no está en el léxico, se asume que es un sustantivo (N)
    porque en los comandos de tareas las palabras desconocidas
    suelen ser parte de la tarea misma (ej: 'comprar', 'leche',
    'estudiar', 'PLN')."""
    palabra = palabra.lower()
    if palabra in lexico:
        return lexico[palabra]
    # Las palabras no reconocidas se tratan como sustantivos
    # para permitir tareas con palabras que no están en el léxico
    return ["N"]


def es_categoria(palabra, cat):
    """Verifica si una palabra puede tener una categoría específica."""
    return cat in categorias(palabra)

# ============================================================
# PARTE 3: DFA para validar la estructura del comando
# ============================================================

# El DFA tiene los siguientes estados:
#   Q0  — estado inicial, espera verbo
#   Q1  — después del verbo, dentro del SN (tarea)
#   Q2  — dentro del SN, después de un determinante
#   Q3  — después del SN, espera preposición (destino/tiempo)
#   Q4  — dentro del destino (PREP + DET + N)
#   Q5  — comando completo (con destino o tiempo)
#   QE  — estado de error
# Los estados Q1 y Q5 son de aceptación: un comando con verbo + SN
# también es válido aunque no tenga destino o tiempo explícito.

# Tabla de transiciones del DFA
# Formato: (estado_actual, categoria) -> estado_siguiente
transiciones = {
    # Desde Q0 (inicio): solo verbos pueden empezar
    ("Q0", "V_AGREGAR"):   "Q1",
    ("Q0", "V_ELIMINAR"):  "Q1",
    ("Q0", "V_RECORDAR"):  "Q1",
    ("Q0", "V_LISTAR"):    "Q1",

    # Desde Q1 (después del verbo): viene el SN
    ("Q1", "N"):           "Q1",  # más sustantivos = tarea compuesta
    ("Q1", "DET"):         "Q2",  # determinante inicia un SN
    ("Q1", "ADJ"):         "Q1",  # adjetivo como filtro
    ("Q1", "PREP"):        "Q3",  # pasamos a destino/tiempo
    ("Q1", "TIEMPO"):      "Q5",  # "recuérdame mañana" tiempo directo

    # Desde Q2 (det dentro del SN)
    ("Q2", "N"):           "Q1",  # DET + N, volvemos a Q1
    ("Q2", "ADJ"):         "Q2",  # DET + ADJ, esperamos N
    ("Q2", "TIEMPO"):      "Q5",  # "el lunes" como tiempo

    # Desde Q3 (después de preposición)
    ("Q3", "DET"):         "Q4",  # "a mi", "de la", "para el"
    ("Q3", "N"):           "Q5",  # "a lista", "de compras"
    ("Q3", "TIEMPO"):      "Q5",  # "para mañana"

    # Desde Q4 (dentro del destino)
    ("Q4", "N"):           "Q5",  # "a mi lista" completo
    ("Q4", "TIEMPO"):      "Q5",  # "el lunes"
    ("Q4", "ADJ"):         "Q4",  # "mi lista personal"
}

def tokenizar(oracion):
    """Función principal: tokeniza una oración usando el DFA.
    Retorna una lista de (token, categoria) y un booleano
    que indica si el comando es válido estructuralmente."""

    tokens = re.findall(r'\b\w+\b', oracion.lower().strip())
    if not tokens:
        return [], False

    resultado = []
    estado = "Q0"
    valido = True

    for token in tokens:
        cats = categorias(token)

        # Buscamos la primera categoría que permita una transición
        # desde el estado actual
        encontrada = False
        for cat in cats:
            if (estado, cat) in transiciones:
                resultado.append((token, cat))
                estado = transiciones[(estado, cat)]
                encontrada = True
                break

        if not encontrada:
            # No hay transición posible desde este estado
            resultado.append((token, cats[0]))
            estado = "QE"
            valido = False

    # El estado final debe ser de aceptación.
    # Q1 = verbo + SN completo, Q5 = verbo + SN + destino/tiempo
    if estado not in ("Q1", "Q5",):
        valido = False

    return resultado, valido


# ============================================================
# PARTE 4: Pruebas del tokenizer
# ============================================================

def probar_tokenizer():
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

    print("=== Pruebas del Tokenizer (DFA) ===\n")
    for oracion in oraciones:
        resultado, valido = tokenizar(oracion)
        print(f"Entrada: '{oracion}'")
        print(f"Tokens:  {resultado}")
        print(f"Válido:  {valido}\n")


if __name__ == "__main__":
    probar_tokenizer()
