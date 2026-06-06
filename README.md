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

## Definicion formal del DFA

El DFA se define como la 5-tupla (Q, Σ, δ, q0, F):

- **Q** = {Q0, Q1, Q2, Q3, Q4, Q5, QE}
- **Σ** = {V_AGREGAR, V_ELIMINAR, V_RECORDAR, V_LISTAR, DET, N, ADJ, PREP, TIEMPO}
- **q0** = Q0
- **F** = {Q1, Q5}
- **δ**: tabla de transiciones en tokenizer.py

Estados:
- Q0: inicio, espera verbo
- Q1: despues del verbo, construyendo SN
- Q2: despues de un determinante
- Q3: despues de una preposicion
- Q4: dentro del destino/tiempo
- Q5: comando completo (aceptacion)
- QE: error

## Definicion formal de la gramatica

G = (V, T, P, S) donde:

- **V** (no terminales) = {CMD, SN, DESTINO, FTIEMPO}
- **T** (terminales) = {V_AGREGAR, V_ELIMINAR, V_RECORDAR, V_LISTAR, DET, N, ADJ, PREP, TIEMPO}
- **S** = CMD
- **P**: producciones en grammar.py

Las reglas cubren 4 tipos de comando:
1. Agregar: CMD → V_AGREGAR SN DESTINO | V_AGREGAR SN FTIEMPO | V_AGREGAR SN
2. Eliminar: CMD → V_ELIMINAR SN DESTINO | V_ELIMINAR SN
3. Recordar: CMD → V_RECORDAR SN FTIEMPO | V_RECORDAR SN
4. Listar: CMD → V_LISTAR SN | V_LISTAR

## Dependencias

Python 3.6+. Sin dependencias externas.
