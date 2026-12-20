# H22 — Sistemas de swing en el universo de crecimiento (pre-registro, 2026-12-20)

Escrito ANTES de ejecutar. Solo enmiendas fechadas posteriores.

## 0. Pregunta
¿Los sistemas ya definidos (H7 Minervini, H8 Kell, H9b caídas, H10 O'Neil y H21 Luk, sin tocar parámetros) funcionan mejor si solo se aplican a acciones de crecimiento? No se crean sistemas nuevos.

## 1. Universo de crecimiento (punto en el tiempo)
Miembros del S&P 500 en cada fecha (incluye deslistadas) cuyo **crecimiento de ingresos interanual del último trimestre presentado (SEC, disponible el día hábil siguiente a la presentación, caduca a los 200 días) es ≥ 15 %**. Umbral fijado ahora. Valores sin dato SEC quedan fuera. **Limitación mayor:** es un subconjunto de crecimiento *dentro del S&P 500*; no incluye small/mid caps de crecimiento fuera del índice, porque no hay un universo histórico point-in-time de ellas en los datos disponibles. El rango de fuerza relativa de H7/H8/H10 se calcula entre las acciones de crecimiento.

## 2. Procedimiento
Cada sistema se simula con sus parámetros originales (`v24_h7.CFG`, `v24_kell.CFG`, `v24_dip.CFG`, `v24_oneil.CFG`, y `v24_luk` para H21) en (a) el universo completo y (b) el universo de crecimiento, con placebo propio del universo (10 semillas), costes y entradas igual que en esas pruebas. `V24_REGIMEN=2015`: 2015–2020, 2021–2026; réplica 2011–2014.

## 3. Criterios (por sistema; Bonferroni k = 5, IC al 99 %)
- G1: N ≥ 300 y R medio > 0 con IC inferior > 0 en 2015–2026 (universo de crecimiento).
- G2: R medio > 0 en 2015–2020 y en 2021–2026.
- G3: diferencia de R con el placebo del mismo universo > 0 con IC inferior > 0.
- G4: el R medio en crecimiento supera al del universo completo (diferencia de medias por remuestreo de meses, IC inferior > 0): ¿ayuda restringirse a crecimiento?
- G5: réplica 2011–2014: R medio > 0 y diferencia con placebo > 0 (signo).
Candidato = G1–G3 y G5. "El crecimiento ayuda" = además G4. H21 se evalúa con sus criterios A1–A5 de `V24_H21_MARTIN_LUK.md` y G4.

## 4. Limitaciones
Solo S&P 500; operaciones solapadas y no una cartera; cobertura SEC parcial; R no comparable entre sistemas con distintos stops; los resultados son por operación y no demuestran superar al índice por sí mismos.
