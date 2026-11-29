<!-- informe generado por `tools/fase_py.py --informe`; no se edita a mano: se regenera -->
# Acoplamiento de tipos por sujeto — 7 arboles, seis coordenadas

Cada sujeto lleva las mismas coordenadas y la lista que las convierte en trabajo: `t` (cuota de tipo sobre las aristas), `sigma` (cuota nacida en el arbol de pruebas), `t_prod` (cuota dentro del nucleo) y la espina (en cuantos modulos aterriza la masa de tipo del nucleo, y en cuales). El ancho del intervalo que `(t, sigma)` deja sobre `t_prod` se publica junto a `t_prod` porque decide si la pareja basta o si el nucleo hay que medirlo; cuando el ancho supera al propio nucleo, la pareja no lo contiene.
La quinta coordenada es el precio: cuanta de esa masa de tipo vive en el grafo que se ejecuta y cuantos modulos del nucleo hay que blindar, ordenando por ese grafo, para cubrir tres cuartos de ella.
La sexta es la escalera: cuantos modulos pide cada lector —`import`, `import` mas diferidas, y las anotaciones— para cubrir nueve decimos de esa misma masa, con el residuo que solo ve un resolutor de anotaciones. La magnitud es barata de saber; el domicilio de la masa y el lector que hace falta para hallarlo, no.
La septima es el precio de ordenar sin separar la fase: el lector que ve todas las aristas pide mas modulos que el de tipo en todos los sujetos medidos, asi que la separacion no es un refinamiento del diagnostico sino su condicion de uso.

Todo lo que sigue sale de tres capturas versionadas —cero red, cero AST, cero arbol abierto— y de una sola gramatica: 3.14.8.

- `medicion_fase.json` · medido_en `2026-11-29T03:03:03+00:00` · 6 filas
- `medicion_oos.json` · medido_en `2026-11-29T03:24:45+00:00` · 1 filas
- `medicion_espina.json` · medido_en `2026-11-29T04:19:08+00:00` · 7 filas

Cualquier arbol se mide con el mismo instrumento y sin red: `python3 tools/fase_py.py --sujeto mio=RUTA --escalera --ciego` publica los tres peldaños, el lector minimo de ese arbol y lo que cuesta no separar la fase.
El alcance es resolucion Python (`sys.path`, `__init__.py`, imports relativos): un monorepo TypeScript resuelve por `exports`, `paths` y `node_modules`, asi que estas cifras no lo describen y su auditoria pide el instrumento de resolucion de paquetes.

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
| masa de tipo en el grafo que ejecuta | 39 de 39 (100,0 %) |
| presupuesto para tres cuartos | 5 de 145 modulos (3,4 %) |
| escalera a nueve decimos de 39 aristas | `import` 70 (48,3 %) · `import+deferred` 41 (28,3 %) · anotaciones 10 (6,9 %), sobre 145 modulos |
| residuo de anotacion | 0 destino(s) que solo ve el resolutor |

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
| masa de tipo en el grafo que ejecuta | 132 de 150 (88,0 %) |
| presupuesto para tres cuartos | 53 de 576 modulos (9,2 %) |
| escalera a nueve decimos de 150 aristas | `import` inaccesible · `import+deferred` inaccesible · anotaciones 50 (8,7 %), sobre 576 modulos |
| residuo de anotacion | 18 destino(s) que solo ve el resolutor |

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
| masa de tipo en el grafo que ejecuta | 6 de 7 (85,7 %) |
| presupuesto para tres cuartos | 7 de 23 modulos (30,4 %) |
| escalera a nueve decimos de 7 aristas | `import` inaccesible · `import+deferred` inaccesible · anotaciones 5 (21,7 %), sobre 23 modulos |
| residuo de anotacion | 1 destino(s) que solo ve el resolutor |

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
| masa de tipo en el grafo que ejecuta | 1 de 1 (100,0 %) |
| presupuesto para tres cuartos | 9 de 557 modulos (1,6 %) |
| escalera a nueve decimos de 1 aristas | `import` 9 (1,6 %) · `import+deferred` 9 (1,6 %) · anotaciones 1 (0,2 %), sobre 557 modulos |
| residuo de anotacion | 0 destino(s) que solo ve el resolutor |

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
| masa de tipo en el grafo que ejecuta | 75 de 78 (96,2 %) |
| presupuesto para tres cuartos | 26 de 68 modulos (38,2 %) |
| escalera a nueve decimos de 78 aristas | `import` inaccesible · `import+deferred` 45 (66,2 %) · anotaciones 21 (30,9 %), sobre 68 modulos |
| residuo de anotacion | 3 destino(s) que solo ve el resolutor |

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
| masa de tipo en el grafo que ejecuta | 102 de 102 (100,0 %) |
| presupuesto para tres cuartos | 59 de 193 modulos (30,6 %) |
| escalera a nueve decimos de 102 aristas | `import` 111 (57,5 %) · `import+deferred` 121 (62,7 %) · anotaciones 25 (13,0 %), sobre 193 modulos |
| residuo de anotacion | 0 destino(s) que solo ve el resolutor |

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
| masa de tipo en el grafo que ejecuta | 29 de 29 (100,0 %) |
| presupuesto para tres cuartos | 42 de 89 modulos (47,2 %) |
| escalera a nueve decimos de 29 aristas | `import` 45 (50,6 %) · `import+deferred` 45 (50,6 %) · anotaciones 13 (14,6 %), sobre 89 modulos |
| residuo de anotacion | 0 destino(s) que solo ve el resolutor |

## El precio del orden

El lector ciego (ordena por la union de las tres fases y acumula la masa de tipo) ve por construccion TODA la masa de tipo —su conjunto contiene al de las anotaciones—, pero eso hace su cobertura un teorema y no una medida. Lo que si se mide es su factura: cuantos modulos del nucleo pide para el mismo objetivo de nueve decimos. Esa diferencia de modulos es lo que se compra al separar la fase.

| sujeto | Sigma | k3 (tipo) | ciego | factor | Sigma_R | nucleo |
|---|---|---|---|---|---|---|
| `rich` | 39 | 10 | 34 | 3,40× | 0 | 145 |
| `textual` | 150 | 50 | 204 | 4,08× | 18 | 576 |
| `httpx` | 7 | 5 | 16 | 3,20× | 1 | 23 |
| `fastapi` | 1 | 1 | 7 | 7,00× | 0 | 557 |
| `pydantic` | 78 | 21 | 32 | 1,52× | 3 | 68 |
| `poetry` | 102 | 25 | 48 | 1,92× | 0 | 193 |
| `aiohttp` | 29 | 13 | 38 | 2,92× | 0 | 89 |

H-P6-15 CONFIRMADA sobre 7 nucleos con espina y masa ejecutable. C1 CONFIRMADA: en los 7 sujetos medidos separar la fase abarata el objetivo; el peor, `fastapi`, pide 7 modulos sin separarla y 1 separandola. C2 CONFIRMADA: en 3 sujetos con residuo la guarda nombra a lo sumo un cuarto de la masa de tipo; el mayor, `textual`, con 18 de 150 aristas. El lector de tipo no compra menos masa: abarata la factura del lector barato —en `poetry`, de 111 a 25 modulos—. Un lector sin fase no sustituye al de tipo —ordena peor— y el residuo que aquel no ve no es lo que encarece el trabajo: el instrumento vende la direccion del refactor, no su tamano.

Precios: N1 autodiagnostico: 1 sujeto(s) — fastapi (9/557); N2 auditoria estatica: 0 sujeto(s); N3 orden profunda: 6 sujeto(s) — rich (70/145), textual (50/576), httpx (5/23), pydantic (45/68), poetry (111/193), aiohttp (45/89).

## Veredictos

`H-P6-11` — H-P6-11 CONFIRMADA sobre 7 nucleos con espina medible. C1 CONFIRMADA: el peor, `pydantic`, pide 8.8 % <= 20 % del nucleo. C2 CONFIRMADA: `todas >= tipo` en 7 de 7 nucleos medidos. El acoplamiento de tipo del nucleo es una espina: se cubre con un presupuesto pequeno de modulos y es mas concentrado que el grafo que lo contiene, asi que el diagnostico se convierte en una lista de ficheros y no en un porcentaje.

`H-P6-12` — H-P6-12 REFUTADA sobre 7 nucleos con espina y runtime medibles. C1 REFUTADA (falsador): en `textual` el grafo ejecutado nombra 1 de 6 modulos de la lista de tipo; faltan textual.css.styles, textual.dom, textual.message_pump. C2 REFUTADA (falsador): en 5 de 7 nucleos el destino mas cargado en ejecucion queda fuera de la espina de tipo; el primero, en `httpx` (`httpx._types`, 2 de 2). Los 26 modulos de la lista si se cargan en ejecucion (26 de 26 presentes en el grafo), pero el prefijo de la mitad no se conserva: la lista es el prefijo de un ranking y el ranking cambia al reproyectar las masas. Quien publique la lista a blindar tiene que resolver anotaciones, y eso separa el instrumento ligero del que vende la remediacion dirigida.

`H-P6-13` — H-P6-13 PARCIAL sobre 7 nucleos con espina y masa ejecutable. C1 CONFIRMADA: el peor, `httpx`, guarda 6 de 7 de la masa de tipo del nucleo en el grafo que ejecuta. C2 EN BANDA MUERTA: en `httpx` blindar tres cuartos de la masa alcanzable pide 7 de 23 modulos, entre un quinto y la mitad del nucleo. 22 de 406 aristas de tipo del nucleo quedan fuera de todo grafo que se ejecute: una de las dos mitades del precio esta resuelta y se publica sola, sin prometer la otra.

`H-P6-14` — H-P6-14 PARCIAL sobre 7 nucleos con espina y masa ejecutable. C1 EN BANDA MUERTA: 3 de 7 sujetos son INACCESIBLE en el peldaño 1 —textual, httpx, pydantic—: mas de un cuarto y hasta la mitad. C2 CONFIRMADA: el residuo de anotacion no pasa de un decimo del nucleo en 3 sujetos; el mayor, `textual`, con 18 destinos en 576 modulos. El peldaño 2 no es gratis: en `poetry` pide 121 modulos frente a 111 del peldaño 1, porque el ranking ordena por la masa que ejecuta y acumula la de tipo. Una de las dos mitades de la escalera esta resuelta y se publica sola: el peldaño que la sostiene y el que no se nombran en las clausulas.

`H-P6-15` — H-P6-15 CONFIRMADA sobre 7 nucleos con espina y masa ejecutable. C1 CONFIRMADA: en los 7 sujetos medidos separar la fase abarata el objetivo; el peor, `fastapi`, pide 7 modulos sin separarla y 1 separandola. C2 CONFIRMADA: en 3 sujetos con residuo la guarda nombra a lo sumo un cuarto de la masa de tipo; el mayor, `textual`, con 18 de 150 aristas. El lector de tipo no compra menos masa: abarata la factura del lector barato —en `poetry`, de 111 a 25 modulos—. Un lector sin fase no sustituye al de tipo —ordena peor— y el residuo que aquel no ve no es lo que encarece el trabajo: el instrumento vende la direccion del refactor, no su tamano.

## Limites declarados

- El lector ciego NO es un cuarto peldaño: un peldaño se lee como potencia que crece con el coste, y este lector es estrictamente peor que el de anotaciones en los siete sujetos medidos. Se publica como cota de lo que cuesta no separar la fase, con la columna de residuo al lado para que no se confunda `ve todo` con `cubre barato`.
- La lista de la mitad es un prefijo por peso del acoplamiento entrante: nombra los modulos cuya firma rompe a mas consumidores, no los que mas importan.
- Dos conjuntos se llaman ejecucion y no son el mismo: H-P6-12 mide la fase `import` —lo que corre al importar el modulo, con `TYPE_CHECKING` plegado a False—, y H-P6-13 mide `import + deferred`, la diferida incluida, porque el import dentro de una funcion tambien se ejecuta, solo que al llamarla. La cobertura y el presupuesto de H-P6-13 son sobre el segundo; la recuperacion y las cabezas de H-P6-12, sobre el primero. Un lector que trate las ramas de tipo como runtime mide otro universo y su lista no es esta.
- El presupuesto de H-P6-13 ordena por `import + deferred`, la lectura mas favorable al lector barato. Con `import` solo el universo alcanzable es un subconjunto y la masa dentro no puede crecer, pero el presupuesto en modulos es funcion del orden y NO se deduce de este: lo mide H-P6-14 en el peldaño 1 y la diferencia entre peldaños es lo que compra plegar la fase diferida.
- Dos presupuestos se llaman `k` y no son el mismo objeto: el de H-P6-13 cubre tres cuartos de la masa ALCANZABLE por el lector de su sujeto, asi que su liston cambia con el lector; el de H-P6-14 cubre nueve decimos de la masa TOTAL, el mismo objetivo en los tres peldaños. Fijar el objetivo es lo que hace comparables los peldaños, no lo que los ordena: la comparacion se publica medida. Un `k` sin su objetivo no es una cifra.
- La escalera no es monotona por construccion: cada peldaño ordena por la masa que EJECUTA y acumula la masa de TIPO, dos vectores distintos, asi que anadir destinos al ranking puede retrasar la cobertura —se publica medido y el caso del censo se nombra en el veredicto—. El mismo desajuste gobierna el peldaño 3: ordenar y acumular el mismo vector es otra proyeccion, y esa es la que H-P6-8 midio en `t`.
- Un sujeto cuya cobertura de resolucion baje de 0,9 o con ficheros ilegibles queda fuera de los veredictos y se nombra en ellos.
