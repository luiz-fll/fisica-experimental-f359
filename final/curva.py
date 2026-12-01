"""Análise pela curva: período de cada ciclo contra a taxa instantânea da parábola.

Para cada ciclo i, com ponto médio t_i:
    τ_i = período do ciclo;  r_i = r(t_i) (taxa instantânea da parábola);
    L·r_i (W);  K_i = τ_i · L·r_i (J), a energia por ciclo.

Dentro de um mesmo ensaio, se o modelo vale com K constante, log τ_i cai com inclinação −1
em log(L·r_i). A inclinação é estimada por mínimos quadrados, com erro padrão e IC95% (n − 2
graus de liberdade). Os ciclos de um ensaio não são independentes; o IC é otimista.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from final.constantes import t_critico_95
from final.massa import taxa_em


def ciclos_com_curva(ciclos: pd.DataFrame, ajuste: dict, l_kj_kg: float) -> pd.DataFrame:
    """Uma linha por ciclo com τ_i, r(t_i), L·r(t_i) e K_i."""
    if len(ciclos) == 0:
        return pd.DataFrame(columns=["t_meio_s", "periodo_s", "taxa_g_s", "L_r_W", "K_J"])
    meio = (ciclos["t_inicio_s"].to_numpy(float) + ciclos["t_fim_s"].to_numpy(float)) / 2.0
    tau = ciclos["periodo_s"].to_numpy(float)
    taxa = np.array([taxa_em(ajuste, t)["taxa_g_s"] for t in meio])
    lr = l_kj_kg * taxa
    k = np.where(lr > 0, tau * lr, np.nan)
    return pd.DataFrame({"t_meio_s": meio, "periodo_s": tau, "taxa_g_s": taxa, "L_r_W": lr, "K_J": k})


def inclinacao_ciclos(curva: pd.DataFrame) -> dict:
    """Inclinação de log τ contra log(L·r) dentro do ensaio, com erro padrão e IC95%."""
    d = curva.dropna(subset=["K_J"])
    d = d[(d["periodo_s"] > 0) & (d["L_r_W"] > 0)]
    n = len(d)
    nan = float("nan")
    if n < 3:
        return {"n": n, "inclinacao": nan, "ep_inclinacao": nan, "ic95_inf": nan, "ic95_sup": nan}
    x = np.log(d["L_r_W"].to_numpy(float))
    y = np.log(d["periodo_s"].to_numpy(float))
    sxx = float(np.sum((x - x.mean()) ** 2))
    if sxx <= 0:
        return {"n": n, "inclinacao": nan, "ep_inclinacao": nan, "ic95_inf": nan, "ic95_sup": nan}
    b = float(np.sum((x - x.mean()) * (y - y.mean())) / sxx)
    a = float(y.mean() - b * x.mean())
    res = y - (a + b * x)
    gl = n - 2
    ep = float(np.sqrt(np.sum(res**2) / gl / sxx))
    tc = t_critico_95(gl)
    return {"n": n, "inclinacao": b, "ep_inclinacao": ep, "ic95_inf": b - tc * ep, "ic95_sup": b + tc * ep}


def k_por_ciclo(curva: pd.DataFrame) -> dict:
    """Média e dispersão (coeficiente de variação) de K_i ao longo do ensaio."""
    k = curva["K_J"].dropna().to_numpy(float)
    if k.size < 2:
        return {"K_medio_ciclos_J": float(k.mean()) if k.size else float("nan"), "cv_K_ciclos": float("nan")}
    return {"K_medio_ciclos_J": float(k.mean()), "cv_K_ciclos": float(k.std(ddof=1) / k.mean())}
