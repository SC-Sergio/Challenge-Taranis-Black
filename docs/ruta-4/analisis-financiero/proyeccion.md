# Proyección del próximo trimestre (T1 del año siguiente)
> Empresa ficticia (kit simulado del Challenge ONE AI for Business G11). Documento generado por `scripts/build_docs.py` el 2026-11-28.


**Método:** con solo cuatro observaciones trimestrales no se entrena ningún modelo de series temporales ni se afirma precisión estadística. Se parte del **T4 real** y se aplican tasas de crecimiento descriptivas y proporciones de costo explícitas. No se modela estacionalidad (no es estimable con un año).

| Concepto (USD) | Conservador | Base | Optimista |
|---|---|---|---|
| Ingresos B2B | USD 8.778.500 | USD 9.530.555 | USD 9.530.555 |
| Ingresos D2C | USD 4.480.500 | USD 4.870.695 | USD 4.870.695 |
| Ingresos brutos | USD 13.259.000 | USD 14.401.250 | USD 14.401.250 |
| Impuestos sobre ventas | USD 2.254.030 | USD 2.448.212 | USD 2.448.212 |
| Cancelaciones | USD 415.581 | USD 451.382 | USD 380.280 |
| Ingresos netos | USD 10.589.389 | USD 11.501.655 | USD 11.572.758 |
| CMV | USD 5.768.654 | USD 6.265.618 | USD 6.265.618 |
| Utilidad bruta | USD 4.820.735 | USD 5.236.037 | USD 5.307.139 |
| Fletes | USD 1.207.163 | USD 1.311.159 | USD 1.160.776 |
| Reentregas | USD 257.264 | USD 279.427 | USD 225.224 |
| Provisión PDD | USD 385.896 | USD 419.141 | USD 346.967 |
| OPEX total | USD 3.841.379 | USD 4.073.239 | USD 3.796.479 |
| Deducciones, costos y gastos | USD 12.279.644 | USD 13.238.452 | USD 12.890.589 |
| EBITDA | USD 979.356 | USD 1.162.798 | USD 1.510.661 |
| Margen EBITDA / ingresos brutos | 7,4 % | 8,1 % | 10,5 % |

Referencia T4 real: ingresos brutos USD 13.400.000; EBITDA USD 1.002.000 (margen 7,5 %).

## Supuestos
- **Conservador:** B2B cae 3 % vs T4 (continúa la desviación negativa de T3–T4 y las cancelaciones). D2C crece 3 % (por debajo del mínimo trimestral observado, 9,9 %). Las líneas operativas deterioradas (fletes, reentregas, cancelaciones, provisiones) se mantienen en su proporción de T4. Gastos administrativos y de marketing se mantienen en el monto de T4. CMV en la proporción real de T4 sobre ingresos brutos.
- **Base:** B2B crece 5,3 % y D2C 12,0 %: promedio del crecimiento trimestral real T1→T4. Las proporciones operativas de T4 se mantienen: no se supone ningún beneficio de iniciativas de IA en el trimestre. CMV en la proporción real de T4 sobre ingresos brutos.
- **Optimista:** Mismo crecimiento que el escenario base. Se recupera el 25 % de la brecha entre la proporción real de T4 y la presupuestada en fletes, reentregas, cancelaciones y provisiones (supuesto: medidas rápidas de estandarización, matriz de alzada y validación de despacho). No supone una implementación completa de IA en el trimestre.
- Comunes: impuestos sobre ventas 17,0 % de los ingresos brutos (observado en los 4 trimestres); CMV (materia prima + mano de obra) en la proporción real de T4 (43,5 %); gastos comerciales en la proporción de T4; gastos administrativos y marketing al monto de T4.

![Proyección](../../../assets/figures/fin_04_proyeccion_escenarios.png)

## Sensibilidad (escenario base, impacto en EBITDA trimestral)
| Supuesto | Impacto (−) | Impacto (+) |
|---|---|---|
| Ingresos B2B ±5 p.p. de crecimiento | −USD 72.670 | USD 72.670 |
| Ingresos D2C ±5 p.p. de crecimiento | −USD 34.930 | USD 34.930 |
| Fletes ±1 p.p. de los ingresos brutos | USD 144.012 | −USD 144.012 |
| Provisión PDD ±0,5 p.p. de los ingresos | USD 72.006 | −USD 72.006 |
| CMV ±1 p.p. de los ingresos | USD 144.013 | −USD 144.012 |

## Riesgos y limitaciones
- Si la tendencia de deterioro de T1→T4 continúa, el escenario base sería optimista: fletes y provisiones crecieron más rápido que los ingresos.
- El escenario optimista supone medidas rápidas sin IA (matriz de alzada, validación de despacho); no supone beneficios de IA en el trimestre.
- No hay datos por pedido, cliente ni mes; tampoco estacionalidad. Los montos en USD de impuestos brasileños son propios del caso simulado.
