"""Ajuste da massa ao longo do ensaio: parábola (método principal) e reta (comparação).

Parábola: m(t) = c0 + c1·t + c2·t², por mínimos quadrados, com incerteza comum u nas massas:
    u  = sqrt( Σ resíduo² / (N − 3) )
    cov(c) = u² · (XᵀX)⁻¹
Taxa média do ensaio (secante em [t0, t1]): r̄ = −(c1 + c2·(t0 + t1))
Taxa instantânea em t: r(t) = −(c1 + 2·c2·t)
A incerteza de uma taxa vem do gradiente em relação a (c0, c1, c2) e da matriz cov.

Reta (comparação): m(t) = a + b·t, com taxa = −b e u_b = u·sqrt(N/Δ), Δ = N·Σt² − (Σt)².
"""

from __future__ import annotations

import numpy as np

from final.constantes import t_critico_95

MIN_LEITURAS_AJUSTE: int = 3
MIN_LEITURAS_PARABOLA: int = 4


def _validar(tempos_s, massas_g):
    t = np.asarray(tempos_s, dtype=float)
    m = np.asarray(massas_g, dtype=float)
    if t.ndim != 1 or t.shape != m.shape:
        raise ValueError("tempos e massas devem ser vetores de mesmo tamanho")
    if not (np.all(np.isfinite(t)) and np.all(np.isfinite(m))):
        raise ValueError("tempos e massas devem ser finitos")
    return t, m


def ajustar_parabola(tempos_s, massas_g) -> dict:
    t, m = _validar(tempos_s, massas_g)
    n = int(t.size)
    if n < MIN_LEITURAS_PARABOLA or np.unique(t).size < 3:
        return {"n": n, "status": "leituras_insuficientes", "coef": np.full(3, np.nan),
                "cov": np.full((3, 3), np.nan), "u_residuos_g": np.nan,
                "residuos_g": np.full(n, np.nan), "t0": float(t.min()) if n else np.nan,
                "t1": float(t.max()) if n else np.nan}
    x = np.column_stack([np.ones(n), t, t**2])
    coef, *_ = np.linalg.lstsq(x, m, rcond=None)
    res = m - x @ coef
    u = float(np.sqrt(np.sum(res**2) / (n - 3)))
    return {"n": n, "status": "ok", "coef": coef, "cov": u**2 * np.linalg.inv(x.T @ x),
            "u_residuos_g": u, "residuos_g": res, "t0": float(t.min()), "t1": float(t.max())}


def taxa_secante(ajuste: dict) -> dict:
    """Taxa média do ensaio, em g/s, com incerteza padrão."""
    c, cov, t0, t1 = ajuste["coef"], ajuste["cov"], ajuste["t0"], ajuste["t1"]
    g = -np.array([0.0, 1.0, t0 + t1])
    return {"taxa_g_s": float(-(c[1] + c[2] * (t0 + t1))), "u_taxa_g_s": float(np.sqrt(g @ cov @ g))}


def taxa_em(ajuste: dict, t: float) -> dict:
    """Taxa instantânea em t (s), em g/s, com incerteza padrão."""
    c, cov = ajuste["coef"], ajuste["cov"]
    g = -np.array([0.0, 1.0, 2.0 * t])
    return {"taxa_g_s": float(-(c[1] + 2.0 * c[2] * t)), "u_taxa_g_s": float(np.sqrt(g @ cov @ g))}


def ajustar_reta(tempos_s, massas_g) -> dict:
    """Reta m = a + b·t (comparação com a parábola)."""
    t, m = _validar(tempos_s, massas_g)
    n = int(t.size)
    vazio = {"n": n, "status": "leituras_insuficientes", "b_g_s": np.nan, "u_b_g_s": np.nan,
             "ic95_taxa_g_s": (np.nan, np.nan)}
    if n < MIN_LEITURAS_AJUSTE or np.unique(t).size < 2:
        return vazio
    sx, sxx = t.sum(), (t**2).sum()
    delta = n * sxx - sx**2
    b = (n * (t * m).sum() - sx * m.sum()) / delta
    a = (m.sum() - b * sx) / n
    res = m - (a + b * t)
    u = float(np.sqrt(np.sum(res**2) / (n - 2)))
    u_b = u * float(np.sqrt(n / delta))
    tc = t_critico_95(n - 2)
    return {"n": n, "status": "ok", "a_g": float(a), "b_g_s": float(b), "u_residuos_g": u,
            "u_b_g_s": u_b, "ic95_taxa_g_s": (float(-b - tc * u_b), float(-b + tc * u_b))}
