"""Propagação de incertezas (primeira ordem) para os produtos do relatório.

- L·r = L·r̄, com incerteza relativa combinada em quadratura da taxa e de L.
- K = τ̄·L·r̄, com incerteza relativa combinada em quadratura de τ̄ e de L·r̄.
Quando a incerteza de L não é estimada (mistura 70 %), o resultado fica NaN, e o relatório diz isso.
"""

from __future__ import annotations

import numpy as np


def propagar_lr(taxa_g_s: float, u_taxa_g_s: float, l_kj_kg: float, incerteza_l_rel: float) -> dict:
    lr = l_kj_kg * taxa_g_s
    u_rel = float(np.hypot(u_taxa_g_s / taxa_g_s, incerteza_l_rel))
    return {"L_r_W": lr, "u_L_r_W": lr * u_rel, "u_L_r_rel": u_rel}


def propagar_K(tau_s: float, u_tau_s: float, lr_w: float, u_lr_rel: float) -> dict:
    k = tau_s * lr_w
    u_rel = float(np.hypot(u_tau_s / tau_s, u_lr_rel))
    return {"K_J": k, "u_K_J": k * u_rel, "u_K_rel": u_rel}
