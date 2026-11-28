import json
import math

import pytest

from taranis import roi as R


def scen(**kw):
    base = dict(nombre="t", inversion_inicial=100_000, costo_recurrente_anual=24_000, capacitacion=0, adopcion=1.0,
                meses_operacion_anio1=12, captura={}, horas_ahorradas_anuales=0, costo_hora=40)
    base.update(kw)
    return R.Scenario(**base)


def test_roi_formula_matches_definition():
    pools = {"p": dict(usd=200_000, tipo="costo")}
    r = R.evaluate(scen(captura={"p": 0.5}), pools)
    # beneficio = 100.000; costos = 100.000 + 24.000 = 124.000
    assert r["beneficio_monetario_anio1"] == pytest.approx(100_000)
    assert r["costos_totales_anio1"] == pytest.approx(124_000)
    assert r["beneficio_neto_anio1"] == pytest.approx(-24_000)
    assert r["roi_anio1_pct"] == pytest.approx(-24_000 / 124_000 * 100)
    assert r["payback_meses"] == pytest.approx(100_000 / ((100_000 - 24_000) / 12))


def test_revenue_pool_uses_contribution_margin():
    pools = {"v": dict(usd=1_000_000, tipo="ingreso")}
    r = R.evaluate(scen(captura={"v": 0.1}, margen_contribucion=0.38), pools)
    assert r["beneficio_monetario_anio1"] == pytest.approx(38_000)


def test_adoption_and_months_prorate():
    pools = {"p": dict(usd=120_000, tipo="costo")}
    r = R.evaluate(scen(captura={"p": 1.0}, adopcion=0.5, meses_operacion_anio1=6), pools)
    assert r["beneficio_monetario_anio1"] == pytest.approx(30_000)


def test_no_payback_when_flow_not_positive():
    r = R.evaluate(scen(captura={}), {})
    assert math.isnan(r["payback_meses"])
    assert r["roi_anio1_pct"] == pytest.approx(-100)


def test_zero_costs_gives_nan_roi():
    r = R.evaluate(scen(inversion_inicial=0, costo_recurrente_anual=0, captura={}), {})
    assert math.isnan(r["roi_anio1_pct"])


def test_capacity_not_in_cash_roi():
    r = R.evaluate(scen(horas_ahorradas_anuales=1000, costo_hora=50), {})
    assert r["valor_capacidad_liberada"] == pytest.approx(50_000)
    assert r["beneficio_monetario_anio1"] == 0


def test_each_pool_assigned_to_single_initiative():
    inis = R.default_initiatives(40, 44)
    seen = {}
    for ini in inis:
        pools = set().union(*[set(s.captura) for s in ini.escenarios])
        for p in pools:
            assert p not in seen, f"Bolsa {p} asignada a {seen.get(p)} y {ini.codigo}"
            seen[p] = ini.codigo


def test_scenarios_ordered_by_net_benefit():
    t = R.roi_table(R.default_initiatives(40, 44))
    for code, g in t.groupby("codigo"):
        v = g.set_index("escenario")["beneficio_neto_anio1"]
        assert v["Conservador"] <= v["Base"] <= v["Optimista"], code


def test_prioritization_weights_and_order():
    assert sum(R.IMPACT_CRITERIA.values()) == pytest.approx(1)
    assert sum(R.EFFORT_CRITERIA.values()) == pytest.approx(1)
    t = R.prioritization_table()
    assert t["codigo"].tolist() == ["IA-1", "IA-3", "IA-2"]
    assert t.loc[t.codigo == "IA-1", "impacto"].iloc[0] == pytest.approx(4.9)


def test_invalid_scores_raise():
    with pytest.raises(ValueError):
        R.weighted({k: 6 for k in R.IMPACT_CRITERIA}, R.IMPACT_CRITERIA)
    with pytest.raises(KeyError):
        R.weighted({}, R.IMPACT_CRITERIA)


def test_processed_roi_consistent(root):
    rates = json.loads((root / "data/processed/cost_rates.json").read_text(encoding="utf-8"))
    import pandas as pd
    expected = R.roi_table(R.default_initiatives(rates["costo_hora_finanzas"], rates["costo_hora_comercial"], rates["comercial_n"]))
    got = pd.read_csv(root / "data/processed/roi.csv")
    assert got["beneficio_neto_anio1"].round(2).tolist() == expected["beneficio_neto_anio1"].round(2).tolist()
