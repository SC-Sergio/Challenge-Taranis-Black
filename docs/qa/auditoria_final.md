# Auditoría final independiente

> Fecha: 2026-11-28. Alcance: informe ejecutivo (DOCX/PDF y su versión en Google Docs), repositorio, datos, cálculos, normativa, enlaces y privacidad. Empresa ficticia (kit simulado del Challenge ONE AI for Business G11).

## Método
1. **Revisión independiente en solo lectura** por un subagente de Claude Code sin el contexto de la sesión. Contrastó el informe con la plantilla oficial de la Ruta 4 y con la guía de entrega, recalculó cifras contra el Excel del kit, revisó referencias legales, enlaces y la separación entre lo simulado y lo real.
2. **Segunda verificación directa** en la sesión principal:
   - recálculo del P&L trimestral;
   - lectura del texto oficial de las normas (BCN LeyChile y Planalto);
   - verificación anónima de enlaces;
   - prueba del dashboard;
   - pruebas automatizadas;
   - auditoría de privacidad del historial de Git.
3. Se corrigieron los hallazgos ALTO y MEDIO. Después se regeneraron los datos derivados, las figuras, la documentación, el DOCX y el PDF, y se repitieron las pruebas.

## Hallazgos

Severidad: CRÍTICO · ALTO · MEDIO · BAJO. No hubo hallazgos CRÍTICOS.

| ID | Requisito | Evidencia revisada | Resultado | Severidad | Hallazgo | Corrección | Estado final |
|---|---|---|---|---|---|---|---|
| A02 | Sin marcadores residuales | PDF de respaldo | No cumplía | ALTO | El PDF era anterior al DOCX y conservaba un marcador `[COMPLETAR]` en el correo; algunos encabezados de tabla aparecían cortados. | PDF regenerado desde el DOCX final con Word (15 páginas). Se verificó la ausencia de marcadores y de encabezados cortados. | Corregido |
| A01 | Identificación del estudiante | Tabla de identificación | Parcial | MEDIO | El correo no estaba confirmado por el estudiante. | Confirmado por el estudiante el 28-11-2026 en la sesión. | Corregido |
| A09 | ROI y recuperación | Tabla ROI del informe; modelo Excel | Parcial | MEDIO | IA-2 mostraba ROI del año 1 negativo junto con una recuperación menor a 12 meses, sin explicar la diferencia. | Nota en el informe: la recuperación se calcula a adopción plena y excluye la rampa del año 1. Subtítulo equivalente en el dashboard. | Corregido |
| A13 | Normativa verificada | FUENTES.md; informe Ruta 0 · E3 | Parcial | MEDIO | La Ley 21.855 estaba confirmada solo con fuentes secundarias, aunque el informe decía "verificado". | Texto oficial leído en BCN: Ley 21.855, D.O. N.º 44.606 del 23-11-2026, numeral 2 (vigencia de la Ley 21.719 el 15-10-2027). También se revisaron las fichas oficiales de las Leyes 19.628 y 21.719 y los arts. 3, 52, 55-A y 65 de la LGPD. FUENTES.md, la política y el informe actualizados. | Corregido |
| A16 | Prompts realmente usados | Informe Ruta 4 · E2; `prompts/registro_prompts.md` | Parcial | MEDIO | Las instrucciones P1–P7 aparecían como prompts literales. P8 citaba una sección inexistente. | Rotuladas como reformulación fiel del prompt maestro (no textos literales del estudiante). P8 ahora remite a este archivo. | Corregido |
| A20 | Proyección con supuestos | `src/taranis/finance.py`; `projection.csv` | Parcial | MEDIO | El escenario "conservador" proyectaba un EBITDA (USD 1,12 M) mayor que el del T4 real (USD 1,00 M), porque el CMV usaba la proporción anual (42,4 %) y no la de T4 (43,5 %). La fila "Costos totales" incluía deducciones de ingresos. | El CMV usa la proporción de T4 en todos los escenarios: EBITDA conservador USD 0,98 M, base USD 1,16 M, optimista USD 1,51 M. Fila renombrada a "Deducciones, costos y gastos". Formato decimal unificado. Nueva prueba: el conservador no supera al T4. | Corregido |
| A24 | Evidencia de supervisión humana | Guía 2.3; EV-017 | Parcial | MEDIO | EV-017 muestra el diseño propuesto, no una revisión del propio trabajo. | El informe declara qué supervisó el estudiante: alcance, decisiones, identificación y revisión antes del envío. EV-017 se rotula como diseño propuesto. No se fabricaron capturas de una revisión personal (ver pendientes). | Corregido en lo verificable; queda la revisión personal |
| A05 | AI Canvas | Informe Ruta 0 · E1 | Parcial | BAJO | El dato "> 40 % del tiempo comercial" figuraba como "dato del kit". | Rotulado como contexto del caso, no del kit de datos. | Corregido |
| A06 | Clasificación del tipo de IA | Informe Ruta 0 · E1 | Cumple | BAJO | IA-2 figuraba como "predictiva" aunque la fase 1 son reglas. | Clasificación precisada: fase 1 = automatización tradicional; fase 2 = aprendizaje no supervisado de anomalías. | Corregido |
| A10 | Sin doble conteo | Dashboard, vista 6 | Parcial | BAJO | El "ROI ampliado con capacidad" de IA-2 puede solapar el ahorro de horas extras. | El KPI se rotula como indicativo. El ROI del informe no incluye capacidad. | Corregido |
| A22 | "Empeoran cada trimestre" | P&L trimestral (Excel) | Cumple | BAJO | Se verificó en USD y frente al presupuesto para las 5 partidas citadas. Gastos administrativos como % de ingresos baja de T1 a T2; otras partidas están cerca del presupuesto. | Frase precisada: "en USD y frente al presupuesto", con mención de las partidas que no empeoran. | Corregido |
| A23 | Anexo de evidencias | Índice de evidencias | Parcial | BAJO | EV-016 (QA) enlazaba una captura del dashboard ajena a la QA. | Captura retirada de EV-016. | Corregido |
| A26 | Privacidad del repositorio | Historial de Git | No cumple | MEDIO | Los materiales originales del curso (guía, plantillas y kit) siguen accesibles en el commit `85ab806`. No hay secretos ni correos en ninguna revisión. | No se reescribe el historial sin autorización (requeriría force push). Plan de saneamiento documentado aparte. | Pendiente de decisión del estudiante |
| A03/A04 | Resumen ≤ 15 líneas; ≤ 2 páginas por etapa de la Ruta 0 | PDF y Google Docs | Cumple | BAJO | Resumen de 14 líneas. Etapas 1–3 dentro de 2 páginas en el PDF de Word. | Verificado también en la exportación de Google Docs. | Cumple |
| A27 | Nombre del documento | Guía 1.4 | Cumple | — | — | Google Docs nativo con el nombre "[Reto Taranis Black] — Ruta 4 (Finanzas y Operaciones) — Sergio Enrique Carey Alegre". | Cumple |

Requisitos que cumplían sin observaciones: A07 (supervisión humana por iniciativa), A08 (matriz y priorización recalculadas), A11 (gestión del cambio), A12 (política), A14 (SIPOC fiel al kit), A15 (Ishikawa y 3 causas), A17 (uso declarado de Claude Code), A18 (panel), A19 (anomalías), A21 (cifras clave) y A25 (lo simulado no se presenta como real).

## Cifras recalculadas contra el Excel del kit

| Indicador | Valor |
|---|---|
| Ingresos brutos | USD 48,5 M frente a 48,6 M presupuestados (−0,2 %) |
| EBITDA | USD 5,77 M frente a 9,848 M (−USD 4,078 M; −41,4 %) |
| Fletes + reentregas + PDD + cancelaciones | Sobrecosto de USD 3,22 M frente al presupuesto |
| Gastos administrativos (adicionales) | USD 0,26 M |
| Incidencias de calidad y alcance | 17 (no todas son de alcance) |

## Verificación normativa (fuentes oficiales)

| Norma | Datos verificados | Relación con el caso |
|---|---|---|
| Ley 19.628 (Chile) | Promulgada el 18-08-1999 y publicada el 28-08-1999; no derogada (BCN) | Vigente; solo aplicaría a tratamientos en Chile |
| Ley 21.719 (Chile) | Promulgada el 25-11-2024 y publicada el 13-12-2024; entra en vigencia el 15-10-2027 (art. primero transitorio, texto BCN) | Obligación futura |
| Ley 21.855 (Chile) | Promulgada el 19-11-2026; D.O. N.º 44.606 del 23-11-2026. Modifica la Ley 21.719: vigencia el 15-10-2027 y Consejo de la Agencia de 5 miembros (BCN, idNorma 1230520) | Explica la fecha de vigencia citada |
| LGPD, Lei 13.709/2018 (Brasil) | Ley de 14-08-2018. Art. 3 (ámbito), art. 52 (multa de hasta 2 % de la facturación, con tope de R$ 50 M por infracción), art. 55-A (ANPD como autarquía de naturaleza especial, redacción de la Lei 15.352/2026) y art. 65 (sanciones desde el 01-08-2021) (Planalto) | Norma principal: la empresa opera en Brasil |
| PL 2338/2023 (Brasil) | No es ley; en trámite en la Cámara | Solo como referencia de tendencia |
| NIST AI RMF 1.0 | Marco voluntario (página oficial disponible) | Referencia metodológica |

La política es una propuesta académica de gobernanza, no una certificación de cumplimiento legal.

## Pruebas y comprobaciones repetidas
- `pytest`: **97 pruebas, 97 aprobadas, 0 fallidas**. Son las 96 anteriores más una nueva sobre el escenario conservador.
- Controles de datos: 205/205.
- Dashboard: las 7 vistas cargan sin excepciones, con gráficos, tablas y controles (10 en ROI y 6 en escenarios). Capturas reales regeneradas en 3 tamaños, sin superposiciones.
- Enlaces del informe: 28 URL únicas (40 hipervínculos) responden HTTP 200 sin sesión, sin pantallas de inicio de sesión ni 404.
- Google Docs: el documento nativo se abrió en un navegador sin cookies. Se ve completo, en modo lector y sin superficies editables. La exportación anónima a PDF (14 páginas) conserva las 5 imágenes y todos los hipervínculos.

## Pendientes que dependen del estudiante
1. Leer el informe completo y confirmar que puede explicarlo y defenderlo (ver `docs/guia_comprension.md`).
2. Enviar personalmente el enlace en la actividad de Alura.
3. Decidir si se sanea el historial de Git (ver el plan de saneamiento en el estado del proyecto).
4. Opcional: agregar su propia evidencia de revisión humana. No se fabricó.
