# Analizador Sintáctico de Comandos en Español

Proyecto Final — Procesamiento de Lenguaje Natural
Universidad del Valle

## Descripción

Sistema que recibe un comando en lenguaje natural para un asistente de tareas,
lo tokeniza usando un DFA, verifica su validez gramatical mediante una CFG
y un parser Earley, construye el árbol de derivación, extrae la intención
(acción + tarea + modificadores) y detecta si el comando es ambiguo.

## Comandos soportados

| Tipo | Ejemplo |
|------|---------|
| Agregar tarea | "agrega comprar leche a mi lista" |
| Eliminar tarea | "elimina comprar leche de mi lista" |
| Recordar | "recuérdame estudiar PLN el lunes" |
| Listar tareas | "lista mis tareas pendientes" |

## Herramientas implementadas

1. Autómata finito determinista (DFA) — tokenización
2. Gramática de contexto libre (CFG) — 4 tipos de comando
3. Parser tipo Earley (chart parser) — análisis sintáctico
4. Árbol de derivación — representación jerárquica
5. Manejo de ambigüedad — detección de múltiples árboles

## Cómo ejecutar

```bash
python main.py
```

Menú interactivo:
- Opción 1: Ingresar un comando manualmente
- Opción 2: Ejecutar casos de prueba predefinidos
- Opción 3: Salir

## Dependencias

Python 3.6+. Sin dependencias externas.
