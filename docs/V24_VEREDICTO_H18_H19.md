# Veredicto H18 y H19 · calidad a precio razonable y calidad de beneficios

Run 50634827543 (commit 121aad0); `results/v24/v24_fund2_50634827543.json`; registro `docs/V24_H18_H19_VALORACION_Y_CALIDAD.md`. Periodo 2015-01 a 2026-10 (141 meses) y réplica 2011-2014 (48 meses), neto de costes, Bonferroni k = 19.

## Resultado: **ninguna cumple los criterios** (no hay evidencia al nivel exigido). Los signos son favorables, pero no se distinguen de cero.

| | CAGR neta | Sharpe | Caída máx. mensual | Exceso mensual medio sobre su universo (IC 99,74 %) |
|---|---|---|---|---|
| H18 Calidad+Barata (~34 acciones) | 14,6 % | 0,84 | −32,9 % | +0,25 % (−0,13 % a +0,64 %) |
| H19 Menos devengos (~77 acciones) | 14,8 % | 0,84 | −31,1 % | +0,23 % (−0,09 % a +0,61 %) |
| Universo puntuado (H18 / H19) | 11,5 % / 11,9 % | | | |
| SPY | 13,8 % | 0,91 | −23,8 % | |

**H18.** V1 falla (el IC incluye 0), V2 pasa (la valoración aporta: Calidad+Barata supera a la calidad cara en +0,12 %/mes en 2015-2020 y +0,58 %/mes en 2021-2026) y V3 pasa (p = 0,001). Exceso positivo en ambos tramos (+0,26 % y +0,25 % al mes, unos 3 puntos al año). Frente a SPY: +0,9 puntos de CAGR, pero con menor Sharpe y más caída, y el IC de la diferencia incluye 0.

**H19.** A1 falla (IC incluye 0), A2 falla (réplica 2011-2014: exceso +0,22 %/mes pero IC 95 % de −0,09 % a +0,53 %; CAGR 18,6 % frente a 15,9 % del universo) y A3 pasa (p = 0,001). Menos devengos supera a Más devengos en 2015-2020 (+0,31 %/mes) y 2021-2026 (+0,14 %/mes).

## Cómo leerlo
- **Signo coherente, evidencia insuficiente.** Todas las comparaciones salen positivas, también en la réplica independiente, pero con 141 (o 48) meses y una dispersión mensual de la diferencia de unos 0,9-1,3 %, un exceso de +0,25 %/mes es compatible con cero. No se puede decir que existan, ni que no existan.
- **El p-valor de permutación (0,001) es el mínimo posible y es optimista.** Solo contempla el ruido de elegir acciones dentro de cada mes y no las sacudidas comunes del mercado; el remuestreo de meses es la prueba más exigente y es la que decide.
- **Beneficio frente a SPY no probado.** Mejor CAGR (+0,9 puntos) sin mejor Sharpe ni menor caída: no supera al S&P 500 por los criterios fijados.
- **Descriptivo (no decide ni se interpreta como hallazgo):** las acciones baratas sin filtrar por calidad rindieron aún más: quintil más barato por beneficios +0,35 %/mes (CAGR 16,1 %) y por ventas +0,37 %/mes (16,7 %), positivas en los dos tramos. Sugiere que lo que aporta es la valoración y no la calidad, pero esa pregunta (H20, valor frente a calidad) no está registrada ni contrastada.

## Limitaciones
Las de H17 (cobertura 51-83 % de miembros, sesgo de supervivencia en fundamentales que favorece a las malas empresas, S&P 500, 12 años) más: valoración con acciones medias diluidas del último trimestre y precio sin ajustar (posibles desajustes con splits recientes); H19 seleccionada a posteriori en 2015-2026 (la réplica 2011-2014 tiene cobertura de solo 51-55 %); cuatro ventanas con cerca de 25-35 acciones tienen mucho ruido.
