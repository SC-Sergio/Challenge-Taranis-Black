"""Pruebas del dashboard con streamlit.testing (ejecuta el script real de la app)."""
import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = "dashboard/app.py"
VIEWS = ["1 · Resumen ejecutivo", "2 · Análisis financiero", "3 · Operaciones", "4 · Anomalías",
         "5 · Escenarios y proyección", "6 · Simulador de ROI", "7 · Gobernanza y metodología"]


def run(root, view=None):
    at = AppTest.from_file(str(root / APP), default_timeout=60)
    at.run()
    if view:
        at.sidebar.radio[0].set_value(view).run()
    return at


@pytest.mark.parametrize("view", VIEWS)
def test_every_view_renders_without_exception(root, view):
    at = run(root, view)
    assert not at.exception, at.exception
    assert at.title[0].value


def test_summary_kpis(root):
    at = run(root)
    html = " ".join(m.value for m in at.markdown)
    assert "USD 48,50 M" in html and "USD 5,77 M" in html and "−41,4 %" in html


def test_financial_filters_empty_selection_warns(root):
    at = run(root, VIEWS[1])
    at.multiselect[0].set_value([]).run()
    assert any("Selecciona al menos" in w.value for w in at.warning)


def test_anomaly_filter_reduces_rows(root):
    at = run(root, VIEWS[3])
    n_all = len(at.dataframe[0].value)
    at.multiselect[1].set_value(["anual"]).run()
    assert 0 < len(at.dataframe[0].value) < n_all


def test_projection_slider_recalculates(root):
    at = run(root, VIEWS[4])
    before = " ".join(m.value for m in at.markdown if "kpi" in m.value)
    at.slider[0].set_value(10.0).run()
    after = " ".join(m.value for m in at.markdown if "kpi" in m.value)
    assert not at.exception
    assert before != after


def test_roi_simulator_recalculates(root):
    at = run(root, VIEWS[5])
    before = [m.value for m in at.markdown if "ROI año 1" in m.value][0]
    at.number_input[0].set_value(10_000.0).run()
    after = [m.value for m in at.markdown if "ROI año 1" in m.value][0]
    assert before != after and not at.exception


def test_roi_simulator_zero_costs_no_crash(root):
    at = run(root, VIEWS[5])
    for i in range(3):
        at.number_input[i].set_value(0.0)
    at.run()
    assert not at.exception
    assert any("n/d" in m.value for m in at.markdown if "ROI año 1" in m.value)
