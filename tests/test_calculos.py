"""Cálculos com resultado conhecido: parábola, reta, taxa, períodos, propagação e curva por ciclo."""

import math

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from final.curva import ciclos_com_curva, inclinacao_ciclos, k_por_ciclo
from final.incertezas import propagar_K, propagar_lr
from final.massa import ajustar_parabola, ajustar_reta, taxa_em, taxa_secante
from final.periodos import construir_ciclos, estatisticas_periodos


def _quad(seed=1, ruido=0.0, c=(41.0, -3e-4, -2e-7)):
    t = np.linspace(20.0, 600.0, 30)
    rng = np.random.default_rng(seed)
    m = c[0] + c[1] * t + c[2] * t**2 + (rng.normal(0, ruido, t.size) if ruido else 0.0)
    return t, m


def test_parabola_sem_ruido_recupera_coeficientes_exatos():
    t, m = _quad()
    a = ajustar_parabola(t, m)
    assert a["coef"] == pytest.approx([41.0, -3e-4, -2e-7], rel=1e-9)
    assert a["u_residuos_g"] < 1e-9


def test_taxa_secante_e_instantanea_exatas_em_quadratica_sem_ruido():
    t, m = _quad()
    a = ajustar_parabola(t, m)
    s = taxa_secante(a)
    assert s["taxa_g_s"] == pytest.approx(3e-4 + 2e-7 * (20.0 + 600.0), rel=1e-9)
    assert taxa_em(a, 20.0)["taxa_g_s"] == pytest.approx(3e-4 + 4e-7 * 20.0, rel=1e-9)
    assert taxa_em(a, 600.0)["taxa_g_s"] == pytest.approx(3e-4 + 4e-7 * 600.0, rel=1e-9)


def test_covariancia_da_parabola_segue_u2_xtx_inverso():
    t, m = _quad(ruido=0.003, seed=4)
    a = ajustar_parabola(t, m)
    x = np.column_stack([np.ones(t.size), t, t**2])
    cov = a["u_residuos_g"] ** 2 * np.linalg.inv(x.T @ x)
    assert a["cov"] == pytest.approx(cov, rel=1e-9)


def test_incerteza_da_taxa_secante_pelo_gradiente():
    t, m = _quad(ruido=0.003, seed=4)
    a = ajustar_parabola(t, m)
    g = -np.array([0.0, 1.0, 20.0 + 600.0])
    assert taxa_secante(a)["u_taxa_g_s"] == pytest.approx(math.sqrt(g @ a["cov"] @ g), rel=1e-12)


def test_reta_coincide_com_polyfit_e_incerteza_padrao():
    t, m = _quad(ruido=0.004, seed=2, c=(41.5, -2e-4, 0.0))
    r = ajustar_reta(t, m)
    b, a0 = np.polyfit(t, m, 1)
    assert r["b_g_s"] == pytest.approx(b, rel=1e-10)
    n = t.size
    delta = n * np.sum(t**2) - np.sum(t) ** 2
    u = math.sqrt(np.sum((m - (a0 + b * t)) ** 2) / (n - 2))
    assert r["u_b_g_s"] == pytest.approx(u * math.sqrt(n / delta), rel=1e-10)


def test_poucas_leituras_nao_ajustam():
    a = ajustar_parabola(np.array([0.0, 10.0, 20.0]), np.array([41.0, 40.9, 40.8]))
    assert a["status"] == "leituras_insuficientes"


def test_estatistica_do_periodo_com_conta_manual():
    x = np.array([6.0, 6.0, 66.0])
    e = estatisticas_periodos(x)
    assert e["media_s"] == pytest.approx(26.0)
    inf, sup = stats.t.interval(0.95, 2, loc=x.mean(), scale=x.std(ddof=1) / np.sqrt(3))
    assert e["ic95_inf_s"] == pytest.approx(inf, rel=1e-12)
    assert e["ic95_sup_s"] == pytest.approx(sup, rel=1e-12)


def test_periodos_sao_diferencas_e_mergulhos_desordenados_sao_recusados():
    c = construir_ciclos(pd.DataFrame({"tempo_seg": [2.0, 8.0, 14.0]}))
    assert c["periodo_s"].tolist() == [6.0, 6.0]
    with pytest.raises(ValueError):
        construir_ciclos(pd.DataFrame({"tempo_seg": [8.0, 2.0, 14.0]}))


def test_propagacao_de_L_r_e_K_com_conta_manual():
    lr = propagar_lr(taxa_g_s=2e-4, u_taxa_g_s=2e-5, l_kj_kg=2442.0, incerteza_l_rel=0.0)
    assert lr["L_r_W"] == pytest.approx(2442.0 * 2e-4)
    assert lr["u_L_r_rel"] == pytest.approx(0.1)
    k = propagar_K(tau_s=20.0, u_tau_s=1.0, lr_w=0.4, u_lr_rel=0.05)
    assert k["K_J"] == pytest.approx(8.0)
    assert k["u_K_J"] / k["K_J"] == pytest.approx(math.hypot(0.05, 0.05))


def test_incerteza_de_L_nao_estimada_propaga_como_nan():
    lr = propagar_lr(taxa_g_s=2e-4, u_taxa_g_s=2e-5, l_kj_kg=920.0, incerteza_l_rel=float("nan"))
    assert math.isnan(lr["u_L_r_W"])


def test_curva_por_ciclo_inclinacao_menos_um_quando_K_constante():
    # τ = K/(L·r(t)) exatamente, com r(t) da parábola: a inclinação por ciclo deve ser −1.
    t = np.linspace(20.0, 600.0, 30)
    c = (41.0, -4e-4, 3e-7)
    a = ajustar_parabola(t, c[0] + c[1] * t + c[2] * t**2)
    ini = np.arange(0.0, 580.0, 20.0)
    ciclos = pd.DataFrame({"t_inicio_s": ini[:-1], "t_fim_s": ini[1:], "periodo_s": np.diff(ini)})
    L = 750.0
    mid = (ciclos["t_inicio_s"] + ciclos["t_fim_s"]) / 2.0
    lr = np.array([L * taxa_em(a, m)["taxa_g_s"] for m in mid])
    ciclos["periodo_s"] = 15.0e0 / lr * 0.3  # τ = K / (L·r)
    curva = ciclos_com_curva(ciclos, a, L)
    inc = inclinacao_ciclos(curva)
    assert inc["inclinacao"] == pytest.approx(-1.0, abs=1e-9)
    assert k_por_ciclo(curva)["cv_K_ciclos"] == pytest.approx(0.0, abs=1e-12)
