# Escalera de 3 peldaños

Reproduce en tu repo, sin instalar nada:

```
uvx --from git+https://github.com/alexisromtz-lab/alexisromtz-lab@v0.3.0 fase-py --sujeto mio=RUTA --recibo-md
```

Devuelve, por sujeto: aristas por fase (`import` / `deferred` / `type`), el lector mínimo que
alcanza el objetivo, el presupuesto de módulos sobre el núcleo, el factor de orden, la
cobertura con su deuda desglosada (aristas no indexadas · módulos omitidos) y el nivel
comercial.

Peldaños:

1. **N1 autodiagnóstico** — el lector barato llega y pide a lo sumo un quinto del núcleo.
2. **N2 auditoría estática** — hace falta `import + deferred`, y cabe.
3. **N3 orden profunda** — solo resuelve anotaciones, o pide más de un quinto del núcleo.

El precio no se publica si no hay calibración: sale `NO_COTIZADO`. Un recibo que cotiza sin
fuente es una cifra inventada con firma.
