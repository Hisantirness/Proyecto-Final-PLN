# CFG para comandos de tareas en espanol
# Cuatro tipos de comandos:
#
#   1. AGREGAR:  "agrega [tarea] a [lista]"
#                 "agrega [tarea] [tiempo]"
#   2. ELIMINAR: "elimina [tarea] de [lista]"
#   3. RECORDAR: "recuérdame [tarea] [tiempo]"
#   4. LISTAR:   "lista [tareas] [filtro]"
#
# Símbolos no terminales:
#   CMD      → comando completo
#   SN       → sintagma nominal (la tarea / comprar leche)
#   DESTINO  → "a mi lista" / "de mi lista"
#   FTIEMPO  → "mañana" / "el lunes" / "urgente mañana"
#
# Símbolos terminales (categorías del tokenizer):
#   V_AGREGAR, V_ELIMINAR, V_RECORDAR, V_LISTAR
#   DET, PREP, N, ADJ, TIEMPO

# Cada no-terminal tiene una lista de producciones posibles

gramatica = {

    # Comando principal — 4 tipos de verbo
    'CMD': [
        ['V_AGREGAR', 'SN', 'DESTINO'],
        ['V_AGREGAR', 'SN', 'FTIEMPO'],
        ['V_AGREGAR', 'SN'],
        ['V_ELIMINAR', 'SN', 'DESTINO'],
        ['V_ELIMINAR', 'SN'],
        ['V_RECORDAR', 'SN', 'FTIEMPO'],
        ['V_RECORDAR', 'SN'],
        ['V_LISTAR', 'SN'],
        ['V_LISTAR'],
    ],

    # Sintagma nominal — puede ser simple o compuesto
    # Las tareas pueden tener varias palabras: "comprar leche",
    # "estudiar PLN", "la tarea urgente"
    'SN': [
        ['N'],
        ['N', 'SN'],          # tarea compuesta: "comprar leche"
        ['N', 'ADJ'],         # "tareas pendientes" sin determinante
        ['DET', 'N'],
        ['DET', 'N', 'ADJ'],
        ['DET', 'N', 'SN'],   # "la tarea urgente" con más
    ],

    # Destino — siempre después de una preposición
    'DESTINO': [
        ['PREP', 'DET', 'N'],
        ['PREP', 'N'],
    ],

    # Frase de tiempo — puede ser palabra suelta o frase
    # TIEMPO es el terminal (token del tokenizer)
    'FTIEMPO': [
        ['TIEMPO'],           # "mañana" directamente
        ['DET', 'TIEMPO'],    # "el lunes"
        ['ADJ', 'TIEMPO'],    # "urgente mañana" (para ambigüedad)
    ],
}

# Simbolo inicial

simbolo_inicial = 'CMD'

# Utilidades para el parser

def es_terminal(simbolo):
    """Un símbolo es terminal si no tiene producciones en la gramática."""
    return simbolo not in gramatica

def producciones_de(simbolo):
    """Retorna la lista de producciones para un no-terminal."""
    return gramatica.get(simbolo, [])

def mostrar_gramatica():
    """Imprime todas las reglas de la gramática."""
    print("=== Gramática de Contexto Libre (CFG) ===\n")
    for lhs, prods in gramatica.items():
        print(f"  {lhs} →")
        for rhs in prods:
            print(f"       {' '.join(rhs)}")
    print()


if __name__ == "__main__":
    mostrar_gramatica()
