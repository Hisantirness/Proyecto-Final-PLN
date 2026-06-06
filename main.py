# ============================================================
# main.py — Interfaz principal del analizador sintáctico
# Proyecto Final — PLN
# Universidad del Valle — Luz Carime Lucumí Hernández
# ============================================================

# Punto de entrada del sistema. Ofrece un menú interactivo
# para ingresar comandos y ver su análisis sintáctico completo.

from analyzer import analizar

# ============================================================
# PARTE 1: Casos de prueba predefinidos
# ============================================================

casos_de_prueba = [
    "agrega comprar leche a mi lista",
    "elimina comprar leche de mi lista",
    "recuérdame estudiar PLN el lunes",
    "lista mis tareas pendientes",
    "agrega la tarea urgente mañana",
    "leche comprar mañana recuérdame",
    "lista tareas",
    "recuerda comprar pan mañana",
    "agrega la tarea urgente a mi lista personal",
]

# ============================================================
# PARTE 2: Menú interactivo
# ============================================================

def mostrar_menu():
    print()
    print("=" * 60)
    print("   ANALIZADOR SINTACTICO DE COMANDOS EN ESPANOL")
    print("   Proyecto Final — PLN")
    print("=" * 60)
    print()
    print("   Comandos disponibles:")
    print("     - agregar tarea")
    print("     - eliminar tarea")
    print("     - recordar algo")
    print("     - listar tareas")
    print()
    print("   Opciones:")
    print("     1. Ingresar un comando")
    print("     2. Ejecutar casos de prueba")
    print("     3. Salir")
    print()

def ingresar_comando():
    print()
    comando = input("Ingresa un comando: ").strip()
    if comando:
        print()
        print("-" * 60)
        resultado = analizar(comando)
        print(resultado)
        print("-" * 60)
    else:
        print("  No ingresaste ningun comando.")

def ejecutar_pruebas():
    print()
    print("-" * 60)
    print("   EJECUTANDO CASOS DE PRUEBA")
    print("-" * 60)
    print()
    for i, caso in enumerate(casos_de_prueba, 1):
        print(f"  Caso {i}: '{caso}'")
        print("-" * 60)
        resultado = analizar(caso)
        print(resultado)
        print("-" * 60)
        print()

# ============================================================
# PARTE 3: Bucle principal
# ============================================================

def main():
    while True:
        mostrar_menu()
        opcion = input("  Selecciona una opcion (1-3): ").strip()

        if opcion == "1":
            ingresar_comando()
        elif opcion == "2":
            ejecutar_pruebas()
        elif opcion == "3":
            print()
            print("  Saliendo del analizador...")
            print("  Bye!")
            print()
            break
        else:
            print("  Opcion no valida. Intenta de nuevo.")


if __name__ == "__main__":
    main()
