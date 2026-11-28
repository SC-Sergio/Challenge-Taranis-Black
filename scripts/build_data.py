"""Genera los datos procesados (data/processed) a partir del kit oficial privado.

Uso:  .venv\\Scripts\\python scripts\\build_data.py
Requiere el kit en private/source/kit (o la variable TARANIS_KIT_DIR). No modifica los originales.
Solo se publican agregados financieros del caso ficticio; no se exportan datos individuales de RR. HH.
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from taranis import finance as F  # noqa: E402
from taranis import roi as R  # noqa: E402
from taranis.data import count_formulas, kit_dir, load_finance  # noqa: E402
from taranis.quality import DATA_DICTIONARY, quality_issues  # noqa: E402

OUT = ROOT / "data" / "processed"
HOURS_PER_MONTH = 176


def cost_rates() -> dict:
    """Costo hora promedio a partir de salarios AGREGADOS de la base simulada de RR. HH."""
    path = kit_dir() / "04_Base_de_colaboradores_People_Analytics.xlsx"
    df = pd.read_excel(path, sheet_name=0)
    df.columns = ["id", "nombre", "genero", "depto", "cargo", "ingreso", "meses", "salario", "modelo",
                  "aus", "enps", "estado", "dias", "motivo", "resumen"]
    act = df[df["estado"].str.strip().str.lower() == "activo"]
    fin_roles = ["Asistente financiero", "Analista de Crédito y Cobranza"]
    sales_roles = ["SDR Junior", "SDR Pleno", "Consultor Comercial B2B", "Ejecutivo de Cuentas Senior"]
    fin = act[act["cargo"].isin(fin_roles)]
    sales = act[act["cargo"].isin(sales_roles)]
    return {
        "fuente": "04_Base_de_colaboradores_People_Analytics.xlsx (solo agregados; colaboradores activos)",
        "horas_mes": HOURS_PER_MONTH,
        "finanzas_roles": fin_roles, "finanzas_n": int(len(fin)),
        "finanzas_salario_promedio_usd": round(float(fin["salario"].mean()), 2),
        "costo_hora_finanzas": round(float(fin["salario"].mean()) / HOURS_PER_MONTH, 2),
        "comercial_roles": sales_roles, "comercial_n": int(len(sales)),
        "comercial_salario_promedio_usd": round(float(sales["salario"].mean()), 2),
        "costo_hora_comercial": round(float(sales["salario"].mean()) / HOURS_PER_MONTH, 2),
        "nota": "Salario base mensual sin cargas sociales ni beneficios (supuesto conservador).",
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fd = load_finance()
    formulas = count_formulas()

    fd.pl.reset_index().to_csv(OUT / "pl_wide.csv", index=False, encoding="utf-8")
    F.long_pl(fd).to_csv(OUT / "pl_long.csv", index=False, encoding="utf-8")
    prods = fd.products.reset_index()
    comp_bud = prods.loc[prods.key != "total", "ppto_anual"].sum()
    comp_real = prods.loc[prods.key != "total", "real_anual"].sum()
    prods["participacion_calc_ppto"] = prods["ppto_anual"] / comp_bud
    prods["participacion_calc_real"] = prods["real_anual"] / comp_real
    prods.to_csv(OUT / "products.csv", index=False, encoding="utf-8")
    fd.operations.reset_index().to_csv(OUT / "operations.csv", index=False, encoding="utf-8")
    F.margins(fd).to_csv(OUT / "margins.csv", index=False, encoding="utf-8")
    F.ebitda_bridge(fd).to_csv(OUT / "ebitda_bridge.csv", index=False, encoding="utf-8")
    ver = F.verify_workbook(fd)
    ver.to_csv(OUT / "verification.csv", index=False, encoding="utf-8")
    an = F.detect_anomalies(fd)
    an.to_csv(OUT / "anomalies.csv", index=False, encoding="utf-8")
    F.deterioration_trends(fd).to_csv(OUT / "trends.csv", index=False, encoding="utf-8")
    scen = F.default_scenarios(fd)
    F.projection_table(fd, scen).to_csv(OUT / "projection.csv", index=False, encoding="utf-8")
    F.sensitivity(fd).to_csv(OUT / "sensitivity.csv", index=False, encoding="utf-8")
    with open(OUT / "projection_assumptions.json", "w", encoding="utf-8") as fh:
        json.dump([s.__dict__ for s in scen], fh, ensure_ascii=False, indent=2)

    rates = cost_rates()
    with open(OUT / "cost_rates.json", "w", encoding="utf-8") as fh:
        json.dump(rates, fh, ensure_ascii=False, indent=2)
    inis = R.default_initiatives(rates["costo_hora_finanzas"], rates["costo_hora_comercial"], rates["comercial_n"])
    R.roi_table(inis).to_csv(OUT / "roi.csv", index=False, encoding="utf-8")
    R.prioritization_table().to_csv(OUT / "prioritization.csv", index=False, encoding="utf-8")
    with open(OUT / "roi_assumptions.json", "w", encoding="utf-8") as fh:
        json.dump({
            "loss_pools": R.LOSS_POOLS, "margen_contribucion": R.CONTRIBUTION_MARGIN,
            "iniciativas": [{"codigo": i.codigo, "nombre": i.nombre, "supuestos": i.supuestos,
                             "escenarios": [s.__dict__ for s in i.escenarios]} for i in inis],
            "criterios_impacto": R.IMPACT_CRITERIA, "criterios_esfuerzo": R.EFFORT_CRITERIA, "puntajes": R.SCORES,
        }, fh, ensure_ascii=False, indent=2)

    qi = quality_issues(fd, formulas)
    qi.to_csv(OUT / "quality_issues.csv", index=False, encoding="utf-8")
    pd.DataFrame(DATA_DICTIONARY, columns=["archivo", "campo", "unidad", "descripcion"]).to_csv(
        OUT / "data_dictionary.csv", index=False, encoding="utf-8")

    pl = fd.pl
    summary = {
        "generado": date.today().isoformat(),
        "fuente": "Kit de datos simulados Taranis Black (ONE AI for Business G11) — empresa ficticia",
        "controles_verificacion": int(len(ver)), "controles_ok": int(ver["ok"].sum()),
        "formulas_en_excel": formulas,
        "kpis": {k: {"ppto": float(pl.loc[k, "anual_ppto"]), "real": float(pl.loc[k, "anual_real"])}
                 for k in ["ing_bruto", "ing_b2b", "ing_d2c", "ing_neto", "lucro_bruto", "ebitda", "lucro_liquido",
                           "gx_fletes", "gx_reentregas", "gx_pdd", "cancelaciones", "gx_admin"]},
        "anomalias": {"total": int(len(an)), **an["severidad"].value_counts().to_dict()},
    }
    with open(OUT / "summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("Costo hora:", rates)


if __name__ == "__main__":
    main()
