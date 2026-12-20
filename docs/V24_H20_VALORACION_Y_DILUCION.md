# H20 — Valoración barata y baja dilución (pre-registro, 2026-12-20)

Escrito ANTES de ejecutar. Solo enmiendas fechadas posteriores.

## Origen y advertencia honesta
Las cuatro señales salen del barrido (`V24_VEREDICTO_BARRIDO_PARAMETROS.md`), donde ya se vieron los signos de 2021–26 y 2011–14. Por tanto **no son datos fuera de muestra puros**: hay sesgo de selección. Las anomalías de emisión neta de acciones y de valoración tienen respaldo en la literatura, pero el resultado aquí solo puede reducir, no eliminar, ese sesgo. No hay datos nuevos posteriores a 2026-10-30.

## Carteras (largas, equiponderadas, rebalanceo mensual, universo = miembros del S&P 500 en cada fecha, costes 0,10 %/lado, señal al cierre t, operación al cierre siguiente)
1. `baja_dilucion`: quintil con menor `dil_chg`.
2. `ep_alto`: quintil con mayor E/P (E>0).
3. `sp_alto`: quintil con mayor ventas/capitalización.
4. `cfo_alto`: quintil con mayor flujo de caja operativo/capitalización.
Referencia: universo con dato válido (mismo mes), y SPY. k = 4 hipótesis (Bonferroni).

## Criterios (todos, por cartera)
- C1: exceso neto medio mensual vs universo > 0 en 2015–2020 y en 2021–2026, e IC bootstrap por bloques (nivel 1−0,05/4) del exceso 2015–2026 con límite inferior > 0.
- C2: exceso medio > 0 con IC95 inferior > 0 en la réplica 2011–2014.
- C3: permutación (misma cantidad de acciones al azar del universo) p < 0,05/4.
- Supera al S&P 500: C1–C3 y además CAGR neta > SPY, IC del exceso vs SPY con límite inferior > 0 y Sharpe ≥ SPY.
Sin cumplir C1–C3 → sin evidencia. Cobertura y limitaciones del barrido se heredan (fundamentales 49–74 %).
