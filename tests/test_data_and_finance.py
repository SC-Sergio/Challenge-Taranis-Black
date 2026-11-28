import math
import shutil

import pandas as pd
import pytest
from openpyxl import load_workbook

from conftest import requires_kit
from taranis import finance as F
from taranis.data import FIN_FILE, SchemaError, kit_dir, load_finance, parse_number_unit
from taranis.processed import load_finance_processed


# ---------------------------------------------------------------- lectura y esquema
@requires_kit
def test_reads_three_sheets_and_19_lines():
    fd = load_finance()
    assert len(fd.pl) == 19
    assert len(fd.products) == 5
    assert len(fd.operations) == 5


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_finance(tmp_path / "no_existe.xlsx")


@requires_kit
def test_schema_error_on_altered_header(tmp_path):
    dst = tmp_path / FIN_FILE
    shutil.copy(kit_dir() / FIN_FILE, dst)
    wb = load_workbook(dst)
    wb["Resultados_trimestrales"]["C1"] = "Columna cambiada"
    wb.save(dst)
    with pytest.raises(SchemaError):
        load_finance(dst)


@requires_kit
def test_schema_error_on_missing_sheet(tmp_path):
    dst = tmp_path / FIN_FILE
    shutil.copy(kit_dir() / FIN_FILE, dst)
    wb = load_workbook(dst)
    del wb["Ingresos_por_producto"]
    wb.save(dst)
    with pytest.raises(SchemaError):
        load_finance(dst)


@requires_kit
def test_original_kit_not_modified_by_reading():
    p = kit_dir() / FIN_FILE
    before = p.stat().st_mtime
    load_finance()
    assert p.stat().st_mtime == before


@pytest.mark.parametrize("text,expected", [
    ("7 días laborables", 7), ("Max. 4 horas", 4), ("2.8% de la facturación", 2.8), ("< 0.5 % de las NF-e", 0.5),
    ("USD 1.250.000 / año en pedidos cancelados", 1_250_000), ("USD 180.000 / año", 180_000), ("sin número", math.nan),
])
def test_parse_number_unit(text, expected):
    got = parse_number_unit(text)
    if math.isnan(expected):
        assert math.isnan(got)
    else:
        assert got == expected


def test_processed_matches_source(fd):
    proc = load_finance_processed()
    pd.testing.assert_frame_equal(proc.pl[[c for c in proc.pl.columns if c.endswith(("_ppto", "_real"))]],
                                  fd.pl[[c for c in fd.pl.columns if c.endswith(("_ppto", "_real"))]], check_dtype=False)


# ---------------------------------------------------------------- cifras de referencia de la consigna
@pytest.mark.parametrize("key,col,value", [
    ("ing_bruto", "anual_ppto", 48_600_000), ("ing_bruto", "anual_real", 48_500_000), ("ing_b2b", "anual_real", 33_600_000),
    ("ebitda", "anual_ppto", 9_848_000), ("ebitda", "anual_real", 5_770_000),
    ("lucro_liquido", "anual_ppto", 5_965_080), ("lucro_liquido", "anual_real", 3_108_600),
])
def test_reference_figures(fd, key, col, value):
    assert fd.pl.loc[key, col] == value


def test_operational_reference_figures(fd):
    ops = fd.operations
    assert (ops.loc["cierre_contable", "actual"], ops.loc["cierre_contable", "meta"]) == (7, 2)
    assert (ops.loc["homologacion_credito", "actual"], ops.loc["homologacion_credito", "meta"]) == (48, 4)
    assert ops.loc["fletes_emergencia", "actual"] == 2.8 and ops.loc["divergencia_facturacion", "actual"] == 6.8
    assert ops["impacto_anual_usd"].tolist() == [180_000, 1_250_000, 960_000, 390_000, 1_110_000]


def test_product_totals(fd):
    assert fd.products.loc["total", "real_anual"] == 47_400_000
    assert fd.products.loc["total", "ppto_anual"] == 48_000_000


# ---------------------------------------------------------------- cálculos
def test_variance_convention():
    assert F.variance(100, 110) == (10, 0.10)
    dv, dp = F.variance(-100, -150)  # costo mayor que el presupuesto => desfavorable
    assert dv == -50 and dp == -0.5


def test_safe_div_zero_and_nan():
    assert math.isnan(F.safe_div(1, 0))
    assert math.isnan(F.safe_div(1, float("nan")))
    assert math.isnan(F.variance(0, 10)[1])


@requires_kit
def test_all_workbook_controls_pass():
    ver = F.verify_workbook(load_finance())
    assert len(ver) == 205
    assert ver["ok"].all(), ver[~ver["ok"]]


def test_subtotals_independent_recalculation(fd):
    pl = fd.pl
    for p in ["T1", "T2", "T3", "T4", "anual"]:
        c = f"{p}_real"
        ebitda = (pl.loc["ing_b2b", c] + pl.loc["ing_d2c", c] + pl.loc["impuestos", c] + pl.loc["cancelaciones", c]
                  + pl.loc["cmv_mp", c] + pl.loc["cmv_mo", c] + sum(pl.loc[k, c] for k in
                  ["gx_comercial", "gx_fletes", "gx_reentregas", "gx_admin", "gx_pdd", "gx_marketing"]))
        assert ebitda == pytest.approx(pl.loc["ebitda", c])


def test_margins(fd):
    m = F.margins(fd)
    real = m[(m.periodo == "anual") & (m.escenario == "Real")].iloc[0]
    assert real["margen_ebitda_s_brutos"] == pytest.approx(5_770_000 / 48_500_000)
    assert real["margen_bruto_s_brutos"] == pytest.approx(0.38)


def test_ebitda_bridge_closes(fd):
    b = F.ebitda_bridge(fd)
    assert b.iloc[0]["valor"] + b.iloc[1:-1]["valor"].sum() == pytest.approx(b.iloc[-1]["valor"])


def test_anomalies_respect_materiality(fd):
    an = F.detect_anomalies(fd)
    m = F.MATERIALITY
    for _, r in an.iterrows():
        a, p = abs(r["desviacion_usd"]), abs(r["desviacion_pct"])
        if r["periodo"] == "anual":
            assert a >= m["anual_abs_usd"] or (p >= m["anual_pct"] and a >= m["anual_pct_min_abs"])
        else:
            assert a >= m["trim_abs_usd"] and p >= m["trim_pct"]
    assert an["id"].is_unique
    top = an.iloc[0]
    assert top["severidad"] == "Crítica"
    fletes = an[(an.key == "gx_fletes") & (an.periodo == "anual")].iloc[0]
    assert fletes["desviacion_usd"] == -1_360_000


def test_deterioration_trend_lines(fd):
    keys = set(F.deterioration_trends(fd)["key"])
    assert {"gx_fletes", "gx_reentregas", "gx_pdd", "cancelaciones", "gx_admin"} <= keys


# ---------------------------------------------------------------- proyección (segunda implementación independiente)
def test_projection_base_independent(fd):
    pl = fd.pl
    s = F.default_scenarios(fd)[1]
    res = F.project_next_quarter(fd, s)
    gb = [pl.loc["ing_b2b", f"T{i}_real"] for i in range(1, 5)]
    gd = [pl.loc["ing_d2c", f"T{i}_real"] for i in range(1, 5)]
    mb = sum((gb[i] - gb[i - 1]) / gb[i - 1] for i in range(1, 4)) / 3
    md = sum((gd[i] - gd[i - 1]) / gd[i - 1] for i in range(1, 4)) / 3
    gross = gb[-1] * (1 + round(mb, 4)) + gd[-1] * (1 + round(md, 4))
    t4 = pl.loc["ing_bruto", "T4_real"]
    ratio = lambda k: -pl.loc[k, "T4_real"] / t4  # noqa: E731
    cmv = ratio("cmv_mp") + ratio("cmv_mo")
    ebitda = gross * (1 - 0.17 - ratio("cancelaciones") - cmv - ratio("gx_comercial") - ratio("gx_fletes")
                      - ratio("gx_reentregas") - ratio("gx_pdd")) + pl.loc["gx_admin", "T4_real"] + pl.loc["gx_marketing", "T4_real"]
    assert res["ingresos_brutos"] == pytest.approx(gross)
    assert res["ebitda"] == pytest.approx(ebitda)


def test_projection_scenarios_ordered(fd):
    t = F.projection_table(fd)
    e = t.set_index("escenario")["ebitda"]
    assert e["Conservador"] < e["Base"] < e["Optimista"]


def test_projection_conservative_not_above_t4(fd):
    """Un escenario conservador no debe superar el EBITDA del último trimestre real (auditoría A20)."""
    e = F.projection_table(fd).set_index("escenario")["ebitda"]
    assert e["Conservador"] <= fd.pl.loc["ebitda", "T4_real"]


def test_recovery_full_returns_budget_ratio(fd):
    s = F.ProjectionAssumptions("x", crec_b2b=0, crec_d2c=0, recuperacion_operativa=1.0)
    r = F.project_next_quarter(fd, s)
    bud_ratio = -fd.pl.loc["gx_fletes", "T4_ppto"] / fd.pl.loc["ing_bruto", "T4_ppto"]
    assert r["fletes"] / r["ingresos_brutos"] == pytest.approx(bud_ratio)


def test_sensitivity_symmetric(fd):
    s = F.sensitivity(fd)
    assert (s["impacto_ebitda_menos"] + s["impacto_ebitda_mas"]).abs().max() < 1e-6
