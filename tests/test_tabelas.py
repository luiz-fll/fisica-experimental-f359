"""Tabelas: concordância das hipóteses, tratamento de incertezas não estimadas, valores do parcial."""

import numpy as np

from final import tabelas
from final.constantes import PARCIAL_X_ETANOL_MISTURA


def _fake(id_, liq, dia, tau, lr, u_lr=0.01):
    return {"id": id_, "liquido": liq, "dia": dia, "temperatura_c": 23.0, "umidade_pct": 60.0,
            "periodo": {"media_s": tau, "erro_padrao_media_s": 0.5, "n": 10},
            "lr": {"L_r_W": lr, "u_L_r_W": u_lr}}


def test_H1_concorda_quando_ordem_observada_coincide_com_L_r():
    # Observada: etanol 15 s < iso 16 s < água 25 s. Prevista (L·r decrescente): etanol > iso > água.
    res = [_fake("a", "agua", "2026-10-19", 25.0, 0.30), _fake("b", "alcool 70%", "2026-10-19", 15.0, 0.55),
           _fake("c", "alcool 99%", "2026-10-19", 16.0, 0.44)]
    df, _ = tabelas.tabela_hipoteses(res)
    assert bool(df.iloc[0]["H1_concorda"]) is True


def test_H2_usa_indice_do_parcial_e_detecta_inversao():
    # Índice do parcial: iso 270432 > mistura 233236 > água 139457, logo τ(iso) < τ(mist) < τ(água).
    res = [_fake("a", "agua", "2026-10-26", 25.0, 0.3), _fake("b", "alcool 70%", "2026-10-26", 26.0, 0.4),
           _fake("c", "alcool 99%", "2026-10-26", 18.0, 0.4)]
    df, _ = tabelas.tabela_hipoteses(res)
    assert bool(df.iloc[0]["H2_concorda"]) is False  # observado: iso < água < mistura


def test_tabela_parcial_tem_etanol_puro_e_mistura():
    df, tex = tabelas.tabela_parcial()
    nomes = df["substancia"].tolist()
    assert any("Etanol puro" in n for n in nomes)
    assert any("mistura" in n for n in nomes)
    assert "\\begin{tabular}" in tex
    assert PARCIAL_X_ETANOL_MISTURA == 0.48


def test_incerteza_nao_estimada_aparece_como_texto_na_tabela_de_filmagens():
    res = [{"id": "x", "liquido": "alcool 70%", "dia": "2026-10-19",
            "periodo": {"media_s": 17.0, "erro_padrao_media_s": 1.0, "n": 30},
            "taxa": {"taxa_g_s": 4.7e-4, "u_taxa_g_s": 1e-5}, "lr": {"L_r_W": 0.43, "u_L_r_W": np.nan}}]
    df, tex = tabelas.tabela_filmagens(res)
    assert "não estimada" in tex
