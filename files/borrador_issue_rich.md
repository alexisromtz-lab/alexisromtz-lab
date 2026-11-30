<!-- BORRADOR. No abrir en GitHub. El acto publico lo decide el dueno (A0.11). -->

# Dos tests de `tests/test_console.py` no se ejecutan: el segundo `def` borra el primero

**Sujeto:** `Textualize/rich` @ `3a109ccdffe5b2d0e30684a304fbd388e99ce57b`
**Fichero:** `tests/test_console.py`
**Medido:** 2026-11-30, con el AST del propio fichero. Cero ejecucion.

## Hecho

En Python, dos `def` con el mismo nombre en el mismo modulo no son dos tests: son uno. El
segundo sustituye al primero en el namespace del modulo, y pytest solo colecciona el que
sobrevive. En este fichero hay **97 definiciones de test de nivel de modulo y 95 nombres
unicos**: dos funciones existen en el fichero y no existen en la corrida.

| nombre | lineas | sobrevive | nunca corre |
|---|---|---|---|
| `test_soft_wrap` | 47, 603 | 603 | **47** |
| `test_force_color` | 952, 967 | 967 | **952** |

## Por que importa

No son duplicados: son aserciones distintas sobre objetos distintos.

- **`test_console.py:47`** prueba `soft_wrap` como argumento del **constructor**
  (`Console(width=20, soft_wrap=True)`). **`:603`** prueba `soft_wrap` como argumento de
  **`print()`** (`console.print(..., soft_wrap=True)`). La ruta del constructor no tiene
  cobertura desde este fichero.
- **`test_console.py:952`** esta parametrizado con `@pytest.mark.parametrize("env_value",
  ["", "something", "0"])`: tres casos sobre `FORCE_COLOR`. **`:967`** no toma argumentos y
  solo ejercita `FORCE_COLOR=1`. Se pierden **tres casos**, y son justo los del valor vacio
  y el no numerico —donde `FORCE_COLOR` se comporta distinto que `FORCE_COLOR=1`—.

## Reproduccion

```bash
python - <<'EOF'
import ast
arbol = ast.parse(open("tests/test_console.py", encoding="utf-8").read())
vistos = {}
for nodo in arbol.body:                    # solo nivel de modulo
    if isinstance(nodo, ast.FunctionDef) and nodo.name.startswith("test_"):
        vistos.setdefault(nodo.name, []).append(nodo.lineno)
for nombre, lineas in vistos.items():
    if len(lineas) > 1:
        print(nombre, lineas)
EOF
```

Salida: `test_soft_wrap [47, 603]` y `test_force_color [952, 967]`.

## Arreglo propuesto

Renombrar la segunda de cada par y quedarse con las dos aserciones:

- `test_console.py:603` -> `test_soft_wrap_print_argument` (o renombrar `:47` a
  `test_soft_wrap_constructor`, que describe mejor lo que mide).
- `test_console.py:967` -> `test_force_color_terminal`.

Tras renombrar, `97` definiciones = `97` nombres unicos y la corrida gana 4 casos
(`test_soft_wrap` del constructor y los tres de `FORCE_COLOR`).

## Nota de alcance

Esto no dice que rich tenga un fallo de comportamiento: dice que su suite no ejecuta cuatro
casos que su autor escribio. Un `def` repetido no falla, y por eso sobrevive.
