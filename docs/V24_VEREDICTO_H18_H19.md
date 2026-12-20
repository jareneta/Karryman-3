# Veredicto H18 y H19 · calidad a precio razonable y calidad de beneficios

Registro: `docs/V24_H18_H19_VALORACION_Y_CALIDAD.md` (+ enmienda 1). **Resultado final: run 50638729393** (`results/v24/v24_fund2_50638729393.json`), con datos corregidos. Periodo 2015-01 a 2026-10 (141 meses) y réplica 2011-2014, neto de costes, Bonferroni k = 19.

> **Corrección importante.** El primer resultado de H18 (run 50634827543) parecía favorable (+0,25 %/mes sobre el universo) pero era **un artefacto de dos errores de datos** (acciones medias derivadas por resta en el 4.º trimestre y precio ya ajustado por splits frente a acciones de la SEC en unidades de la fecha), que falseaban la valoración. Con los datos corregidos **desaparece**. Ese run y el rerun intermedio quedan superados/invalidados (`results/v24/invalidos/`). H19 no usa acciones y no cambió.

## Resultado: **ninguna cumple los criterios**

| | CAGR neta | Sharpe | Caída máx. mensual | Exceso mensual medio sobre su universo (IC 99,74 %) |
|---|---|---|---|---|
| H18 Calidad+Barata (~40 acciones) | 11,3 % | 0,71 | −34,1 % | −0,004 % (−0,41 % a +0,40 %) |
| H19 Menos devengos (~77 acciones) | 14,8 % | 0,84 | −31,1 % | +0,24 % (−0,09 % a +0,61 %) |
| Universo puntuado | 11,5 % (H18) / 11,9 % (H19) | | | |
| SPY | 13,8 % | 0,91 | −23,8 % | |

**H18.** Exceso ≈ 0 (−0,17 %/mes en 2015-2020 y +0,17 %/mes en 2021-2026: signos contrarios), la valoración no aporta de forma consistente (V2 falla: Calidad+Barata − Calidad cara = −0,43 % y +0,44 %/mes) y p de permutación = 0,36. No hay evidencia de que "calidad a precio razonable" rinda más. Descriptivo: el quintil más barato por beneficios rinde como el universo (10,5 % anual, +0,01 %/mes) y por ventas algo más (13,1 %, +0,15 %/mes; en 2021-2026 +0,34 %/mes), sin significación.

**H19.** Sin cambios respecto al primer run: exceso +0,24 %/mes (IC −0,09 % a +0,61 %), positivo en 2015-2020 (+0,29 %) y 2021-2026 (+0,18 %) y en la réplica 2011-2014 (+0,21 %/mes, IC 95 % −0,10 % a +0,53 %). A1 y A2 fallan por el IC; A3 pasa (p = 0,001, mínimo posible, optimista: no recoge las sacudidas comunes del mercado). Signo favorable y coherente en tres periodos, pero **estadísticamente indistinguible de cero** con 12-15 años de datos. Q5 rinde +1 punto anual más que SPY sin mejorar Sharpe ni caída; no supera al S&P 500 por los criterios fijados. H19 está además seleccionada a posteriori sobre un resultado descriptivo de H17.

## Limitaciones
Cobertura de fundamentales 51-83 % de miembros (sesgo de supervivencia que favorece a las malas empresas); cobertura de valoración 71 %; solo S&P 500; sin impuestos; los datos de acciones de la SEC son medias diluidas del último trimestre, no el recuento exacto actual. Lección del episodio: un resultado favorable que depende de un cálculo de datos nuevo debe verificarse con casos conocidos antes de creerlo.
