"""Referência independente sobre os dados reais (numpy/scipy, sem o pipeline) e metadados."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from final import analisar
from final.pipeline import processar_filmagem

RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / "final" / "dados"
METADADOS = RAIZ / "final" / "metadados_filmagens.csv"
pytestmark = pytest.mark.skipif(not DADOS.is_dir(), reason="final/dados ausente")

L_REF = {"agua": 44.00 / 18.015 * 1000.0, "alcool 99%": 45.0 / 60.095 * 1000.0, "alcool 70%": 0.70 * 42.3 / 46.069 * 1000.0 + 0.30 * 44.00 / 18.015 * 1000.0}


def _referencia(pasta: Path) -> dict:
    cond = pd.read_csv(pasta / "condicoes.csv").iloc[0]
    m = pd.read_csv(pasta / "massa.csv")
    mg = np.sort(pd.read_csv(pasta / "mergulhadas.csv")["tempo_seg"].to_numpy(float))
    t, y = m["tempo_seg"].to_numpy(float), m["massa_g"].to_numpy(float)
    c2, c1, c0 = np.polyfit(t, y, 2)
    t0, t1 = t.min(), t.max()
    taxa_sec = -(c1 + c2 * (t0 + t1))  # g/s
    per = np.diff(mg)
    return {"liquido": cond["liquido"], "taxa_g_s": taxa_sec, "tau": per.mean(),
            "lr": L_REF[cond["liquido"]] * taxa_sec, "taxa_inicial": -(c1 + 2 * c2 * t0),
            "taxa_final": -(c1 + 2 * c2 * t1)}


@pytest.fixture(scope="module")
def resultados():
    out = {}
    for item in analisar.validar_lote(sorted(analisar.descobrir_filmagens(DADOS))):
        assert item["status"] == "valida", item["id"]
        out[item["id"]] = processar_filmagem(item["filmagem"])
    return out


@pytest.mark.parametrize("pasta", sorted(analisar.descobrir_filmagens(DADOS)) if DADOS.is_dir() else [],
                         ids=lambda p: p.name)
def test_pipeline_coincide_com_referencia_independente(pasta, resultados):
    ref = _referencia(pasta)
    r = resultados[pasta.name]
    assert r["taxa"]["taxa_g_s"] == pytest.approx(ref["taxa_g_s"], rel=1e-9)
    assert r["periodo"]["media_s"] == pytest.approx(ref["tau"], rel=1e-12)
    assert r["L_kj_kg"] == pytest.approx(L_REF[ref["liquido"]], rel=1e-9)
    assert r["lr"]["L_r_W"] == pytest.approx(ref["lr"], rel=1e-9)
    assert r["taxa_inicial"]["taxa_g_s"] == pytest.approx(ref["taxa_inicial"], rel=1e-9)
    assert r["taxa_final"]["taxa_g_s"] == pytest.approx(ref["taxa_final"], rel=1e-9)


def test_metadados_de_dia_e_caixa_batem_com_condicoes():
    meta = pd.read_csv(METADADOS)
    assert len(meta) == 9
    assert set(meta["caixa_balanca"]) == {"aberta"}
    for _, m in meta.iterrows():
        cond = pd.read_csv(DADOS / m["id"] / "condicoes.csv").iloc[0]
        assert cond["dia"] == m["dia"], m["id"]
