<!-- informe generado por `tools/fase_py.py --informe`; no se edita a mano: se regenera -->
# Acoplamiento de tipos por sujeto — 7 arboles, cuatro coordenadas

Cada sujeto lleva las mismas coordenadas y la lista que las convierte en trabajo: `t` (cuota de tipo sobre las aristas), `sigma` (cuota nacida en el arbol de pruebas), `t_prod` (cuota dentro del nucleo) y la espina (en cuantos modulos aterriza la masa de tipo del nucleo, y en cuales). El ancho del intervalo que `(t, sigma)` deja sobre `t_prod` se publica junto a `t_prod` porque decide si la pareja basta o si el nucleo hay que medirlo; cuando el ancho supera al propio nucleo, la pareja no lo contiene.

Todo lo que sigue sale de tres capturas versionadas —cero red, cero AST, cero arbol abierto— y de una sola gramatica: 3.14.8.

- `medicion_fase.json` · medido_en `2026-11-29T03:03:03+00:00` · 6 filas
- `medicion_oos.json` · medido_en `2026-11-29T03:24:45+00:00` · 1 filas
- `medicion_espina.json` · medido_en `2026-11-29T04:19:08+00:00` · 7 filas

## `rich` @ `3a109cc`

| coordenada | valor |
|---|---|
| `t` | 5,0 % |
| `sigma` | 24,8 % |
| `t_prod` | 6,7 % |
| ancho de `(t, sigma)` | 0,0666 |
| nucleo | 145 de 212 modulos |
| destinos de tipo | 13 |
| masa de tipo en el nucleo | 39 de 779 aristas |
| lista de la mitad (tipo) | `rich.console` (25) |
| recuperacion por el grafo ejecutado | 1 de 1 en el prefijo de la mitad; 1 de 1 cargados en ejecucion |

## `textual` @ `5e5b7ef`

| coordenada | valor |
|---|---|
| `t` | 4,7 % |
| `sigma` | 35,8 % |
| `t_prod` | 7,3 % |
| ancho de `(t, sigma)` | 0,0733 |
| nucleo | 576 de 987 modulos |
| destinos de tipo | 65 |
| masa de tipo en el nucleo | 150 de 3190 aristas |
| lista de la mitad (tipo) | `textual.app` (27) · `textual.widget` (20) · `textual.dom` (14) · `textual.screen` (6) · `textual.message_pump` (5) · `textual.css.styles` (4) |
| recuperacion por el grafo ejecutado | 1 de 6 en el prefijo de la mitad; 6 de 6 cargados en ejecucion; fuera del prefijo `textual.css.styles`, `textual.dom`, `textual.message_pump` |

## `httpx` @ `e347fb5`

| coordenada | valor |
|---|---|
| `t` | 5,6 % |
| `sigma` | 29,0 % |
| `t_prod` | 8,0 % |
| ancho de `(t, sigma)` | 0,0795 |
| nucleo | 23 de 60 modulos |
| destinos de tipo | 5 |
| masa de tipo en el nucleo | 7 de 124 aristas |
| lista de la mitad (tipo) | `httpx._models` (2) · `httpx._urls` (2) |
| recuperacion por el grafo ejecutado | 2 de 2 en el prefijo de la mitad; 2 de 2 cargados en ejecucion |

## `fastapi` @ `05e6df7`

| coordenada | valor |
|---|---|
| `t` | 0,1 % |
| `sigma` | 65,3 % |
| `t_prod` | 0,1 % |
| ancho de `(t, sigma)` | 0,0015 |
| nucleo | 557 de 1233 modulos |
| destinos de tipo | 1 |
| masa de tipo en el nucleo | 1 de 1910 aristas |
| lista de la mitad (tipo) | `fastapi.routing` (1) |
| recuperacion por el grafo ejecutado | 0 de 1 en el prefijo de la mitad; 1 de 1 cargados en ejecucion; fuera del prefijo `fastapi.routing` |

## `pydantic` @ `6449f80`

| coordenada | valor |
|---|---|
| `t` | 1,1 % |
| `sigma` | 96,0 % |
| `t_prod` | 27,3 % |
| ancho de `(t, sigma)` | 0,2797 |
| nucleo | 68 de 3163 modulos |
| destinos de tipo | 28 |
| masa de tipo en el nucleo | 78 de 7093 aristas |
| lista de la mitad (tipo) | `pydantic.fields` (15) · `pydantic.main` (9) · `pydantic` (5) · `pydantic.config` (5) · `pydantic._internal._dataclasses` (4) · `pydantic._internal._namespace_utils` (4) |
| recuperacion por el grafo ejecutado | 3 de 6 en el prefijo de la mitad; 6 de 6 cargados en ejecucion; fuera del prefijo `pydantic._internal._dataclasses`, `pydantic.fields`, `pydantic.main` |

## `poetry` @ `3cc663a`

| coordenada | valor |
|---|---|
| `t` | 26,8 % |
| `sigma` | 57,9 % |
| `t_prod` | 16,1 % |
| ancho de `(t, sigma)` | 0,6377 |
| nucleo | 193 de 452 modulos |
| destinos de tipo | 35 |
| masa de tipo en el nucleo | 102 de 1501 aristas |
| lista de la mitad (tipo) | `poetry.utils.env` (20) · `poetry.poetry` (12) · `poetry.repositories` (8) · `poetry.utils.env.base_env` (7) · `poetry.config.config` (6) |
| recuperacion por el grafo ejecutado | 2 de 5 en el prefijo de la mitad; 5 de 5 cargados en ejecucion; fuera del prefijo `poetry.poetry`, `poetry.repositories`, `poetry.utils.env.base_env` |

## `aiohttp` @ `34cd9be`

| coordenada | valor |
|---|---|
| `t` | 4,4 % |
| `sigma` | 49,9 % |
| `t_prod` | 8,4 % |
| ancho de `(t, sigma)` | 0,0872 |
| nucleo | 89 de 173 modulos |
| destinos de tipo | 15 |
| masa de tipo en el nucleo | 29 de 686 aristas |
| lista de la mitad (tipo) | `aiohttp.web_app` (4) · `aiohttp.web_request` (4) · `aiohttp.client` (3) · `aiohttp.client_reqrep` (3) · `aiohttp.http_parser` (2) |
| recuperacion por el grafo ejecutado | 0 de 5 en el prefijo de la mitad; 5 de 5 cargados en ejecucion; fuera del prefijo `aiohttp.client`, `aiohttp.client_reqrep`, `aiohttp.http_parser` |

## Veredictos

`H-P6-11` — H-P6-11 CONFIRMADA sobre 7 nucleos con espina medible. C1 CONFIRMADA: el peor, `pydantic`, pide 8.8 % <= 20 % del nucleo. C2 CONFIRMADA: `todas >= tipo` en 7 de 7 nucleos medidos. El acoplamiento de tipo del nucleo es una espina: se cubre con un presupuesto pequeno de modulos y es mas concentrado que el grafo que lo contiene, asi que el diagnostico se convierte en una lista de ficheros y no en un porcentaje.

`H-P6-12` — H-P6-12 REFUTADA sobre 7 nucleos con espina y runtime medibles. C1 REFUTADA (falsador): en `textual` el grafo ejecutado nombra 1 de 6 modulos de la lista de tipo; faltan textual.css.styles, textual.dom, textual.message_pump. C2 REFUTADA (falsador): en 5 de 7 nucleos el destino mas cargado en ejecucion queda fuera de la espina de tipo; el primero, en `httpx` (`httpx._types`, 2 de 2). Los 26 modulos de la lista si se cargan en ejecucion (26 de 26 presentes en el grafo), pero el prefijo de la mitad no se conserva: la lista es el prefijo de un ranking y el ranking cambia al reproyectar las masas. Quien publique la lista a blindar tiene que resolver anotaciones, y eso separa el instrumento ligero del que vende la remediacion dirigida.

## Limites declarados

- La lista de la mitad es un prefijo por peso del acoplamiento entrante: nombra los modulos cuya firma rompe a mas consumidores, no los que mas importan.
- El grafo ejecutado es la fase `import` con `TYPE_CHECKING` plegado a False. Un lector que trate las ramas de tipo como runtime mide otro universo y su lista no es esta.
- Un sujeto cuya cobertura de resolucion baje de 0,9 o con ficheros ilegibles queda fuera de los dos veredictos y se nombra en ellos.
