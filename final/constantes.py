"""Constantes físicas e estimativas do plano (relatório parcial).

Calor latente e pressão de vapor: NIST Chemistry WebBook e NIST-JANAF, a 298,15 K.
Tabela de referência e estimativa da mistura: exatamente como no relatório parcial.
"""

from __future__ import annotations

import math

from scipy import stats

R_GAS_J_MOL_K: float = 8.314462618
T_REFERENCIA_K: float = 298.15

# Calor latente de vaporização (ΔvapH, kJ/mol) e massa molar (g/mol) do NIST.
M_AGUA_G_MOL: float = 18.015
DVAP_AGUA_KJ_MOL: float = 44.00
M_ISOPROPANOL_G_MOL: float = 60.095
DVAP_ISOPROPANOL_KJ_MOL: float = 45.0
DVAP_ISOPROPANOL_INCERTEZA_KJ_MOL: float = 3.0

LIQUIDOS_CONHECIDOS: tuple[str, ...] = ("agua", "alcool 70%", "alcool 99%")

# Tabela 1 do relatório parcial: (M em g/mol, P_v em kPa, L em kJ/kg).
PARCIAL_TABELA: dict[str, tuple[float, float, float]] = {
    "agua": (18.015, 3.17, 2442.0),
    "isopropanol": (60.096, 6.0, 750.0),
    "etanol": (46.069, 7.9, 920.0),
}
# Fração molar de etanol na mistura 70 %, como no parcial.
PARCIAL_X_ETANOL_MISTURA: float = 0.48
# Composição da mistura 70 % em massa (nominal) e incerteza relativa do calor latente do etanol (NIST).
MASSA_ETANOL_MISTURA: float = 0.70
U_REL_L_ETANOL_NIST: float = 0.95 / 100.0  # 0,4 kJ/mol em 42,3 kJ/mol


def l_puro_kj_kg(dvap_kj_mol: float, massa_molar_g_mol: float) -> float:
    """L = ΔvapH / M, em kJ/kg."""
    return dvap_kj_mol / massa_molar_g_mol * 1000.0


def indice_parcial(m_g_mol: float, pv_kpa: float, l_kj_kg: float) -> float:
    """Índice M·P_v·L da heurística do plano (proporcional a 1/τ)."""
    return m_g_mol * pv_kpa * l_kj_kg


def indice_mistura_parcial(x_etanol: float = PARCIAL_X_ETANOL_MISTURA) -> float:
    """Σ x_i·M_i·P_i·L_i para etanol e água, como no parcial (soma ponderada pela fração molar)."""
    me, pe, le = PARCIAL_TABELA["etanol"]
    mw, pw, lw = PARCIAL_TABELA["agua"]
    return x_etanol * me * pe * le + (1.0 - x_etanol) * mw * pw * lw


def l_mistura_liquido_kj_kg(w_etanol: float = MASSA_ETANOL_MISTURA) -> float:
    """Calor latente da mistura ponderado pela composição do LÍQUIDO (fração mássica).

    Premissa do modelo, consistente com a heurística do parcial (que pondera pela composição do
    líquido): L = w·L_etanol + (1 − w)·L_água. Não é a composição do vapor, que sai primeiro.
    """
    l_et = l_puro_kj_kg(42.3, PARCIAL_TABELA["etanol"][0])
    l_ag = l_puro_kj_kg(DVAP_AGUA_KJ_MOL, M_AGUA_G_MOL)
    return w_etanol * l_et + (1.0 - w_etanol) * l_ag


def incerteza_rel_l_mistura_liquido(w_etanol: float = MASSA_ETANOL_MISTURA) -> float:
    """Incerteza relativa propagada dos calores latentes puros (NIST) para a mistura.

    Não inclui a incerteza da preparação da mistura (ver sensibilidade).
    """
    l_et = l_puro_kj_kg(42.3, PARCIAL_TABELA["etanol"][0])
    u_abs = w_etanol * U_REL_L_ETANOL_NIST * l_et
    return u_abs / l_mistura_liquido_kj_kg(w_etanol)


def l_mistura_vapor_inicio_kj_kg(x_etanol_liquido: float = 0.477) -> float:
    """Sensibilidade: L efetivo com a composição do vapor no início (lei de Raoult ideal)."""
    pe, pw = PARCIAL_TABELA["etanol"][1], PARCIAL_TABELA["agua"][1]
    me, mw = PARCIAL_TABELA["etanol"][0], PARCIAL_TABELA["agua"][0]
    y_e = x_etanol_liquido * pe / (x_etanol_liquido * pe + (1 - x_etanol_liquido) * pw)
    w_e = y_e * me / (y_e * me + (1 - y_e) * mw)
    return l_mistura_liquido_kj_kg(w_e)


def propriedades_liquido(nome: str) -> dict[str, float | str]:
    """Calor latente e incerteza relativa do líquido indicado em condicoes.csv.

    Água e isopropanol: NIST. Mistura 70 %: ponderada pela composição do líquido (ver
    ``l_mistura_liquido_kj_kg``), com incerteza propagada dos calores latentes puros.
    """
    if nome == "agua":
        return {"liquido": nome, "L_kj_kg": l_puro_kj_kg(DVAP_AGUA_KJ_MOL, M_AGUA_G_MOL),
                "incerteza_L_relativa": 0.0}
    if nome == "alcool 99%":
        return {"liquido": nome, "L_kj_kg": l_puro_kj_kg(DVAP_ISOPROPANOL_KJ_MOL, M_ISOPROPANOL_G_MOL),
                "incerteza_L_relativa": DVAP_ISOPROPANOL_INCERTEZA_KJ_MOL / DVAP_ISOPROPANOL_KJ_MOL}
    if nome == "alcool 70%":
        return {"liquido": nome, "L_kj_kg": l_mistura_liquido_kj_kg(),
                "incerteza_L_relativa": incerteza_rel_l_mistura_liquido()}
    raise ValueError(f"líquido desconhecido em condicoes.csv: {nome!r}; esperado um de {LIQUIDOS_CONHECIDOS}")


def t_critico_95(graus_liberdade: float) -> float:
    """Quantil t de 97,5 % para os graus de liberdade dados (g.l. >= 1)."""
    if graus_liberdade < 1:
        raise ValueError("graus de liberdade devem ser >= 1")
    return float(stats.t.ppf(0.975, graus_liberdade))


def l_r_watts(l_kj_kg: float, taxa_g_s: float) -> float:
    """kJ/kg × g/s = W."""
    return l_kj_kg * taxa_g_s
