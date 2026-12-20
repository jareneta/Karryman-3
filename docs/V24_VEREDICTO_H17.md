# Veredicto H17 · fundamentales buenos y éxito de la acción

> **Actualización 2026-12-21 (enmienda 2 del registro).** Se corrigieron dos errores de datos (acciones medias derivadas por resta en el 4.º trimestre; BPA y acciones sin convertir a unidades actuales tras splits) y H17 se repitió: run **50638737835** (`results/v24/v24_fundamentales_50638737835.json`). **La conclusión no cambia**: exceso mensual de Q5 sobre el universo +0,003 % (IC 99,7 %: −0,29 % a +0,25 %); IC medio +0,0066; Q5 11,7 % anual frente a 11,5 % del universo y 13,75 % de SPY; 2015-2020 exceso +0,06 %/mes y 2021-2026 −0,06 %/mes; p de permutación 0,999. El criterio de dilución, antes −0,13 %/mes, queda en +0,006 %/mes (sin efecto). Las cifras de abajo son las del primer run (superado); la tendencia es la misma.

Run 50628291134 (commit 027d874); `results/v24/v24_fundamentales_50628291134.json`; registro `docs/V24_H17_FUNDAMENTALES.md` (+ enmienda 1 sobre empates, antes de ejecutar). Periodo 2015-01 a 2026-10, 141 rebalanceos mensuales, neto de costes.

## Resultado: **no hay evidencia** de que los buenos fundamentales predigan el éxito (F1, F2 y F3 fallan)

| | CAGR neta | Sharpe | Caída máx. mensual |
|---|---|---|---|
| Q5, mejores fundamentales (~95 acciones) | 11,7 % | 0,77 | −26,5 % |
| Universo puntuado (~358) | 11,5 % | 0,73 | −30,8 % |
| Q1, peores fundamentales | 10,1 % | 0,60 | −36,5 % |
| SPY | 13,8 % | 0,91 | −23,8 % |

- **F1:** exceso mensual medio de Q5 sobre el universo +0,006 % (IC 99,7 % de −0,31 % a +0,28 %). Positivo en 2015-2020 (+0,06 %/mes) y negativo en 2021-2026 (−0,05 %/mes).
- **F2:** el coeficiente de información medio es +0,015 en 2015-2020 y −0,003 en 2021-2026 (casi cero); Q5 − Q1 pasa de +0,18 %/mes a −0,05 %/mes. La ventaja sobre Q1 (1,6 puntos de CAGR en el periodo) existe sobre todo en 2015-2020 y no se mantiene después.
- **Éxito mensual frente a SPY:** Q5 49,3 %, Q1 48,3 %, universo 48,6 %: casi idénticos.
- **Q5 frente a SPY:** CAGR 2 puntos menor y Sharpe menor; no supera al S&P 500.
- **Por criterio (descriptivo):** ningún criterio por separado tiene IC 95 % que excluya 0. El que más se acerca es "calidad: beneficio no mayor que el flujo de caja" (+0,15 %/mes, IC −0,06 % a +0,35 %).

## Aviso sobre F3
El p-valor de F3 (0,997) usa como base todos los miembros con rentabilidad, incluidos los que no tienen fundamentales puntuados, mientras F1 usa el universo puntuado; las dos bases no son idénticas. No cambia la conclusión: F1 y F2 fallan por sí solas, y con un exceso de ~0 ninguna base lo volvería significativo.

## Cobertura y sesgo
Se obtuvieron fundamentales para 610 de 755 empresas (bases de ticker). Cobertura de miembros puntuados: 59 % en 2015-2020 y 83 % en 2021-2026; acciones activas 79 %, deslistadas 37 %. Faltan sobre todo deslistadas (quiebras y adquisiciones), lo que **sesga contra encontrar el efecto**: las malas empresas que desaparecieron no están en Q1. No se puede descartar que con datos completos apareciera una ventaja.

## Lectura
Entre las empresas grandes del S&P 500, en 2015-2026, unos fundamentales buenos de los últimos trimestres (crecimiento, márgenes, beneficios, caja, dilución) no se tradujeron en mejor rentabilidad en los meses siguientes: el efecto, pequeño en 2015-2020, desapareció en 2021-2026. Posibles razones, no contrastadas aquí: los fundamentales publicados ya están en el precio (no se midió la valoración), y los umbrales usados son genéricos. No es un resultado sobre "empresas de calidad a largo plazo", sino sobre una regla mensual con estos criterios.
