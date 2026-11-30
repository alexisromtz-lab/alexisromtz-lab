# Escalera de 3 peldaños

Reproduce en tu repo, sin instalar nada:

```
uvx --from git+https://github.com/alexisromtz-lab/alexisromtz-lab@v0.3.1 fase-py --sujeto mio=RUTA --recibo-md
```

Con `--tarifas calibracion_b2b.json` (asset del release `v0.3.1`) el recibo cotiza el nivel
con la fuente que lo declara; sin la bandera sale `NO_COTIZADO`, porque cotizar exige un acto
y una cifra sin fuente es una cifra inventada con firma.

Devuelve, por sujeto: aristas por fase (`import` / `deferred` / `type`), el lector mínimo que
alcanza el objetivo, el presupuesto de módulos sobre el núcleo, el factor de orden y la
cobertura con su deuda desglosada (aristas no indexadas · módulos omitidos).

Peldaños:

1. **N1 autodiagnóstico** — el lector barato llega y pide a lo sumo un quinto del núcleo.
2. **N2 auditoría estática** — hace falta `import + deferred`, y cabe.
3. **N3 orden profunda** — solo resuelve anotaciones, o pide más de un quinto del núcleo.
