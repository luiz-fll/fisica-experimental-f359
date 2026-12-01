"""Processamento de uma filmagem validada: devolve os números que o relatório usa.

Não grava arquivos. A gravação é feita por ``analisar.py``.
"""

from __future__ import annotations

import numpy as np

from final.constantes import indice_parcial, propriedades_liquido, PARCIAL_TABELA
from final.curva import ciclos_com_curva, inclinacao_ciclos, k_por_ciclo
from final.incertezas import propagar_K, propagar_lr
from final.massa import ajustar_parabola, ajustar_reta, taxa_em, taxa_secante
from final.periodos import construir_ciclos, estatisticas_periodos


def processar_filmagem(filmagem: dict) -> dict:
    massa = filmagem["massa"]
    cond = filmagem["condicoes"]
    t_m = massa["tempo_seg"].to_numpy(float)
    y_m = massa["massa_g"].to_numpy(float)

    ciclos = construir_ciclos(filmagem["mergulhadas"])
    per = estatisticas_periodos(ciclos["periodo_s"].to_numpy(dtype=float))

    parab = ajustar_parabola(t_m, y_m)
    sec = taxa_secante(parab)
    reta = ajustar_reta(t_m, y_m)

    props = propriedades_liquido(cond["liquido"])
    lr = propagar_lr(sec["taxa_g_s"], sec["u_taxa_g_s"], props["L_kj_kg"], props["incerteza_L_relativa"])
    k = {}
    if per["n"] >= 2 and np.isfinite(per["erro_padrao_media_s"]):
        k = propagar_K(per["media_s"], per["erro_padrao_media_s"], lr["L_r_W"], lr["u_L_r_rel"])

    curva = ciclos_com_curva(ciclos, parab, props["L_kj_kg"])

    # Cobertura: mergulhos anotados fora do intervalo de leituras (contagem, sem excluir nenhum).
    t_ini, t_fim = float(t_m.min()), float(t_m.max())
    tm = filmagem["mergulhadas"]["tempo_seg"].to_numpy(float)
    dentro = tm[(tm >= t_ini) & (tm <= t_fim)]
    cobertura = {"antes_massa": int((tm < t_ini).sum()), "depois_massa": int((tm > t_fim).sum()),
                 "periodo_dentro_massa_s": float(np.diff(dentro).mean()) if dentro.size > 1 else float("nan")}

    return {
        "id": filmagem["id"], "liquido": cond["liquido"], "dia": cond["dia"],
        "temperatura_c": float(cond["temperatura_c"]), "umidade_pct": float(cond["umidade_pct"]),
        "ciclos": ciclos, "periodo": per,
        "parabola": parab, "taxa": sec, "taxa_inicial": taxa_em(parab, t_ini), "taxa_final": taxa_em(parab, t_fim),
        "reta": reta,
        "L_kj_kg": props["L_kj_kg"], "incerteza_L_rel": props["incerteza_L_relativa"],
        "lr": lr, "K": k, "curva": curva, "inclinacao_curva": inclinacao_ciclos(curva),
        "K_ciclos": k_por_ciclo(curva), "cobertura": cobertura,
        "tracker": filmagem["tracker"], "massa": massa, "mergulhadas": filmagem["mergulhadas"],
        "avisos": [str(p) for p in filmagem.get("avisos", [])],
    }


def indice_da_tabela_parcial() -> dict[str, float]:
    """Índice M·P_v·L de cada líquido da Tabela 1 do parcial (para a tabela do relatório)."""
    return {k: indice_parcial(*v) for k, v in PARCIAL_TABELA.items()}
