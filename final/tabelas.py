"""Tabelas do relatório: CSV para consulta e fragmentos LaTeX para o relatório."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from final import constantes
from final.constantes import PARCIAL_TABELA, PARCIAL_X_ETANOL_MISTURA, indice_mistura_parcial, indice_parcial
from final.figuras import ROTULO, ROTULO_DATA, DIAS

_METADADOS = Path(__file__).resolve().parent / "metadados_filmagens.csv"
ORDEM_LIQ = list(ROTULO)


def _n(x: float, casas: int = 2) -> str:
    if x is None or not np.isfinite(x):
        return "não estimada"
    return f"{x:.{casas}f}".replace(".", ",")


def _esc(c: str) -> str:
    return str(c).replace("\\%", "%").replace("%", "\\%")


def _tex(colunas: str, cab: list[str], linhas: list[list[str]]) -> str:
    out = [f"\\begin{{tabular}}{{{colunas}}}", "\\toprule", " & ".join(cab) + " \\\\", "\\midrule"]
    out += [" & ".join(_esc(c) for c in l) + " \\\\" for l in linhas]
    out += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(out) + "\n"


def _ordenar(resultados: list[dict]) -> list[dict]:
    return sorted(resultados, key=lambda r: (DIAS.index(r["dia"]), ORDEM_LIQ.index(r["liquido"])))


def tabela_parcial() -> tuple[pd.DataFrame, str]:
    """Tabela 1 do parcial (valores e índice M·P_v·L) e estimativa da mistura, como no parcial."""
    nomes = {"agua": "Água", "isopropanol": "Isopropanol 99 %", "etanol": "Etanol puro"}
    rows, tex = [], []
    for chave in ["agua", "isopropanol", "etanol"]:
        m, pv, l = PARCIAL_TABELA[chave]
        idx = indice_parcial(m, pv, l)
        rows.append({"substancia": nomes[chave], "M_g_mol": m, "Pv_kPa": pv, "L_kJ_kg": l, "indice": idx})
        tex.append([nomes[chave], _n(m, 3), _n(pv, 2), _n(l, 0), f"{idx:,.0f}".replace(",", ".")])
    idx_mix = indice_mistura_parcial(PARCIAL_X_ETANOL_MISTURA)
    rows.append({"substancia": "Etanol 70 % (mistura)", "M_g_mol": np.nan, "Pv_kPa": np.nan,
                 "L_kJ_kg": np.nan, "indice": idx_mix})
    tex.append(["Etanol 70 % (mistura, $x_{\\text{etanol}} = 0{,}48$)", "--", "--", "--",
                f"{idx_mix:,.0f}".replace(",", ".")])
    return pd.DataFrame(rows), _tex("lcccc", ["Substância", "$M$ (g/mol)", "$P_v$ (kPa)", "$L$ (kJ/kg)",
                                              "$M\\,P_v\\,L$"], tex)


def tabela_condicoes(resultados: list[dict]) -> tuple[pd.DataFrame, str]:
    meta = pd.read_csv(_METADADOS).set_index("id") if _METADADOS.is_file() else pd.DataFrame()
    rows, tex = [], []
    for r in _ordenar(resultados):
        caixa = str(meta.loc[r["id"], "caixa_balanca"]) if r["id"] in meta.index else "não informado"
        rows.append({"filmagem": r["id"], "liquido": ROTULO[r["liquido"]], "dia": r["dia"],
                     "temperatura_c": r["temperatura_c"], "umidade_pct": r["umidade_pct"], "caixa": caixa})
        tex.append([ROTULO_DATA[r["dia"]], ROTULO[r["liquido"]], _n(r["temperatura_c"], 1),
                    f"{r['umidade_pct']:.0f}", caixa])
    return pd.DataFrame(rows), _tex("llccc", ["Data", "Líquido", "T (\\textdegree C)", "UR (\\%)", "Caixa"], tex)


def tabela_filmagens(resultados: list[dict]) -> tuple[pd.DataFrame, str]:
    rows, tex = [], []
    for r in _ordenar(resultados):
        p = r["periodo"]
        tx = r["taxa"]
        rows.append({"filmagem": r["id"], "liquido": ROTULO[r["liquido"]], "dia": r["dia"],
                     "mergulhos": p["n"] + 1 if p["n"] else 0, "periodo_s": p["media_s"],
                     "periodo_ep_s": p["erro_padrao_media_s"], "taxa_g_min": tx["taxa_g_s"] * 60,
                     "taxa_u_g_min": tx["u_taxa_g_s"] * 60, "L_r_W": r["lr"]["L_r_W"], "L_r_u_W": r["lr"]["u_L_r_W"]})
        tex.append([r["id"].replace("_", "\\_"), ROTULO[r["liquido"]], ROTULO_DATA[r["dia"]][:5],
                    str(p["n"] + 1 if p["n"] else 0),
                    f"{_n(p['media_s'])} $\\pm$ {_n(p['erro_padrao_media_s'])}",
                    f"{_n(tx['taxa_g_s'] * 60, 4)} $\\pm$ {_n(tx['u_taxa_g_s'] * 60, 4)}",
                    (f"{_n(r['lr']['L_r_W'], 3)} $\\pm$ {_n(r['lr']['u_L_r_W'], 3)}"
                     if np.isfinite(r["lr"]["u_L_r_W"]) else f"{_n(r['lr']['L_r_W'], 3)} (incerteza não estimada)")])
    return pd.DataFrame(rows), _tex("llcrrrr", ["Filmagem", "Líquido", "Dia", "Mergulhos", "$\\tau$ (s)",
                                                  "Taxa (g/min)", "$L\\cdot r$ (W)"], tex)


def tabela_taxa_curva(resultados: list[dict]) -> tuple[pd.DataFrame, str]:
    """Taxa média e taxas instantâneas (início e fim) com incerteza padrão, em g/min."""
    rows, tex = [], []
    for r in _ordenar(resultados):
        ini, fim, med = r["taxa_inicial"], r["taxa_final"], r["taxa"]
        rows.append({"filmagem": r["id"], "taxa_media_g_min": med["taxa_g_s"] * 60,
                     "u_taxa_media_g_min": med["u_taxa_g_s"] * 60,
                     "taxa_inicial_g_min": ini["taxa_g_s"] * 60, "u_taxa_inicial_g_min": ini["u_taxa_g_s"] * 60,
                     "taxa_final_g_min": fim["taxa_g_s"] * 60, "u_taxa_final_g_min": fim["u_taxa_g_s"] * 60,
                     "razao_inicial_media": ini["taxa_g_s"] / med["taxa_g_s"],
                     "razao_final_media": fim["taxa_g_s"] / med["taxa_g_s"]})
        tex.append([r["id"].replace("_", "\\_"), f"{_n(med['taxa_g_s'] * 60, 4)} ± {_n(med['u_taxa_g_s'] * 60, 4)}",
                    f"{_n(ini['taxa_g_s'] * 60, 4)} ± {_n(ini['u_taxa_g_s'] * 60, 4)}",
                    f"{_n(fim['taxa_g_s'] * 60, 4)} ± {_n(fim['u_taxa_g_s'] * 60, 4)}",
                    _n(ini["taxa_g_s"] / med["taxa_g_s"], 2), _n(fim["taxa_g_s"] / med["taxa_g_s"], 2)])
    return pd.DataFrame(rows), _tex("lcccc" + "c", ["Filmagem", "Média (g/min)", "Início (g/min)", "Fim (g/min)",
                                               "Início/média", "Fim/média"], tex)


def tabela_periodo(resultados: list[dict]) -> tuple[pd.DataFrame, str]:
    """n de períodos, média, desvio padrão amostral s e u(τ) = s/√n por ensaio."""
    rows, tex = [], []
    for r in _ordenar(resultados):
        p = r["periodo"]
        rows.append({"filmagem": r["id"], "n_periodos": p["n"], "media_s": p["media_s"],
                     "desvio_s": p["desvio_padrao_s"], "u_tau_s": p["erro_padrao_media_s"]})
        tex.append([r["id"].replace("_", "\\_"), str(p["n"]), _n(p["media_s"]), _n(p["desvio_padrao_s"]),
                    _n(p["erro_padrao_media_s"])])
    return pd.DataFrame(rows), _tex("lrrrr", ["Filmagem", "$n$ (períodos)", "$\\bar\\tau$ (s)", "$s$ (s)",
                                              "$u(\\tau) = s/\\sqrt{n}$ (s)"], tex)


def tabela_parabola_exemplo(resultados: list[dict], filmagem: str = "alcool99_dia1") -> tuple[pd.DataFrame, str]:
    """Coeficientes, incertezas e matriz de correlação da parábola de um ensaio (exemplo)."""
    alvo = [x for x in resultados if x["id"] == filmagem]
    if not alvo:  # filmagem de exemplo ausente: tabela vazia, sem falhar
        return pd.DataFrame(columns=["coeficiente", "valor", "incerteza"]), ""
    r = alvo[0]
    p = r["parabola"]
    se = np.sqrt(np.diag(p["cov"]))
    corr = p["cov"] / np.outer(se, se)
    nomes = ["c0", "c1", "c2"]
    rows = [{"coeficiente": nomes[i], "valor": p["coef"][i], "incerteza": se[i],
             **{f"corr_{nomes[j]}": corr[i, j] for j in range(3)}} for i in range(3)]
    tex_coef = [[nomes[i], f"{p['coef'][i]:.6g}".replace(".", ","), f"{se[i]:.3g}".replace(".", ",")] for i in range(3)]
    tex_corr = [[nomes[i]] + [f"{corr[i, j]:.2f}".replace(".", ",") for j in range(3)] for i in range(3)]
    tex = ("\\begin{tabular}{lcc}\\toprule Coeficiente & Valor & Incerteza \\\\ \\midrule\n"
           + "\n".join(" & ".join(x) + " \\\\" for x in tex_coef)
           + "\n\\bottomrule\n\\end{tabular}\n\n"
           + "\\begin{tabular}{lccc}\\toprule & c0 & c1 & c2 \\\\ \\midrule\n"
           + "\n".join(" & ".join(x) + " \\\\" for x in tex_corr)
           + "\n\\bottomrule\n\\end{tabular}\n")
    return pd.DataFrame(rows), tex


def tabela_hipoteses(resultados: list[dict]) -> tuple[pd.DataFrame, str]:
    """Por dia: período e L·r; ordem observada, ordem prevista por L·r (H1) e pelo índice do parcial (H2)."""
    m_idx = {"agua": indice_parcial(*PARCIAL_TABELA["agua"]),
             "alcool 99%": indice_parcial(*PARCIAL_TABELA["isopropanol"]),
             "alcool 70%": indice_mistura_parcial(PARCIAL_X_ETANOL_MISTURA)}
    rows, tex = [], []
    for dia in DIAS:
        g = [r for r in resultados if r["dia"] == dia]
        if len(g) < 2:
            continue
        tau = {r["liquido"]: r["periodo"]["media_s"] for r in g}
        lr = {r["liquido"]: r["lr"]["L_r_W"] for r in g}
        obs = sorted(tau, key=lambda k: tau[k])
        prev_h1 = sorted([k for k in lr if np.isfinite(lr[k])], key=lambda k: -lr[k])
        prev_h2 = sorted([k for k in tau if k in m_idx], key=lambda k: -m_idx[k])  # τ ∝ 1/índice
        lr_vap = dict(lr)
        if "alcool 70%" in lr_vap:
            lr_vap["alcool 70%"] = lr["alcool 70%"] * constantes.l_mistura_vapor_inicio_kj_kg() / constantes.l_mistura_liquido_kj_kg()
        prev_vap = sorted([k for k in lr_vap if np.isfinite(lr_vap[k])], key=lambda k: -lr_vap[k])
        rows.append({"dia": dia, "ordem_observada": " < ".join(ROTULO[k] for k in obs),
                     "H1_ordem_prevista_L_r": " < ".join(ROTULO[k] for k in prev_h1),
                     "H1_concorda": obs == prev_h1,
                     "H1_concorda_com_L_vapor": obs == prev_vap,
                     "H2_ordem_prevista_indice": " < ".join(ROTULO[k] for k in prev_h2),
                     "H2_concorda": obs == prev_h2})
        for r in sorted(g, key=lambda x: ORDEM_LIQ.index(x["liquido"])):
            lr_txt = (f"{_n(r['lr']['L_r_W'], 3)} $\\pm$ {_n(r['lr']['u_L_r_W'], 3)}"
                      if np.isfinite(r["lr"]["u_L_r_W"]) else f"{_n(r['lr']['L_r_W'], 3)} (não estimada)")
            tex.append([ROTULO_DATA[dia][:5], ROTULO[r["liquido"]],
                        f"{_n(r['periodo']['media_s'])} $\\pm$ {_n(r['periodo']['erro_padrao_media_s'])}", lr_txt])
    return pd.DataFrame(rows), _tex("llcc", ["Data", "Líquido", "$\\tau$ (s)", "$L\\cdot r$ (W)"], tex)


def _h2_resolvida(resultados: list[dict], dia: str) -> tuple[bool, bool]:
    """(concorda, todos_os_pares_resolvidos) para H2 em um dia.

    Um par vizinho é resolvido se a diferença de período supera a incerteza combinada (1 σ).
    """
    g = {r["liquido"]: r for r in resultados if r["dia"] == dia}
    ordem = ["alcool 99%", "alcool 70%", "agua"]
    if len(g) < 3 or any(k not in g for k in ordem):
        return False, False
    tau = [g[k]["periodo"]["media_s"] for k in ordem]
    ep = [g[k]["periodo"]["erro_padrao_media_s"] for k in ordem]
    concorda = all(tau[i] < tau[i + 1] for i in range(len(tau) - 1))
    resolvido = all((tau[i + 1] - tau[i]) > np.hypot(ep[i], ep[i + 1]) for i in range(len(tau) - 1))
    return concorda, resolvido


def tabela_ordem_hipoteses(resultados: list[dict]) -> str:
    """Tabela LaTeX por dia: ordem observada, concordância com H1 e H2, e se H2 é resolvida pela incerteza."""
    df, _ = tabela_hipoteses(resultados)
    linhas = []
    for _, x in df.iterrows():
        conc, resolvido = _h2_resolvida(resultados, x["dia"])
        if not conc:
            h2 = "não"
        elif resolvido:
            h2 = "sim"
        else:
            h2 = "sim, não resolvido"
        linhas.append([ROTULO_DATA[x["dia"]][:5], x["ordem_observada"].replace("%", "\\%"),
                       "sim" if x["H1_concorda"] else "não", h2])
    return _tex("lccc", ["Data", "Ordem observada do menor para o maior período", "H1", "H2"], linhas)


def tabela_K(resultados: list[dict]) -> tuple[pd.DataFrame, str]:
    rows, tex = [], []
    for r in _ordenar(resultados):
        k = r["K"]
        kc = r["K_ciclos"]
        rows.append({"filmagem": r["id"], "K_J": k.get("K_J", np.nan), "u_K_J": k.get("u_K_J", np.nan),
                     "K_medio_ciclos_J": kc["K_medio_ciclos_J"], "cv_K_ciclos": kc["cv_K_ciclos"]})
        tex.append([r["id"].replace("_", "\\_"), ROTULO[r["liquido"]],
                    _n(k.get("K_J", np.nan)) if k else "não estimada",
                    _n(k.get("u_K_J", np.nan)) if k else "não estimada",
                    _n(kc["K_medio_ciclos_J"]), _n(kc["cv_K_ciclos"], 2)])
    return pd.DataFrame(rows), _tex("llrrrr", ["Filmagem", "Líquido", "$K$ (J)", "$u_K$ (J)",
                                              "$K$ médio por ciclo (J)", "CV por ciclo"], tex)


def tabela_inclinacao_ciclos(resultados: list[dict]) -> tuple[pd.DataFrame, str]:
    """Inclinação por ciclo com a curva, com IC95% e a variação de L·r ao longo do ensaio.

    Sem limiar de interpretação: a leitura é feita no texto, com base na variação de L·r.
    """
    rows, tex = [], []
    for r in _ordenar(resultados):
        i = r["inclinacao_curva"]
        lr = r["curva"]["L_r_W"].dropna()
        lr = lr[lr > 0]
        variacao = float(lr.max() / lr.min() - 1.0) if len(lr) > 1 else float("nan")
        rows.append({"filmagem": r["id"], "n_ciclos": i["n"], "inclinacao": i["inclinacao"],
                     "ic95_inf": i["ic95_inf"], "ic95_sup": i["ic95_sup"], "variacao_Lr": variacao})
        tex.append([r["id"].replace("_", "\\_"), str(i["n"]), _n(i["inclinacao"]), _n(i["ic95_inf"]),
                    _n(i["ic95_sup"]), _n(variacao * 100, 0) + " %"])
    return pd.DataFrame(rows), _tex("lrrrrr", ["Filmagem", "Ciclos", "Inclinação", "IC95\\% inf.",
                                              "IC95\\% sup.", "Variação de $L\\cdot r$"], tex)


def tabela_modelos(resultados: list[dict]) -> tuple[pd.DataFrame, str]:
    """Desvio dos resíduos (g) da reta, da parábola e de um cúbico, por filmagem (sensibilidade)."""
    rows, tex = [], []
    for r in _ordenar(resultados):
        t = r["massa"]["tempo_seg"].to_numpy(float)
        y = r["massa"]["massa_g"].to_numpy(float)
        n = len(t)
        sd = {}
        for g in (1, 2, 3):
            p = np.polyfit(t, y, g)
            sd[g] = float(np.sqrt(np.sum((y - np.polyval(p, t)) ** 2) / (n - g - 1)))
        # Taxa média pelo cúbico (secante em [t0, t1]) e diferença relativa à da parábola.
        c3 = np.polyfit(t, y, 3)
        dc = np.polyder(np.poly1d(c3))
        taxa_cub = -(float(np.poly1d(np.polyint(dc))(t.max())) - float(np.poly1d(np.polyint(dc))(t.min()))) / (t.max() - t.min())
        taxa_par = r["taxa"]["taxa_g_s"]
        dif = 100.0 * (taxa_cub - taxa_par) / taxa_par
        rows.append({"filmagem": r["id"], "sd_reta_g": sd[1], "sd_parabola_g": sd[2], "sd_cubica_g": sd[3],
                     "taxa_media_cubica_g_min": taxa_cub * 60, "dif_cubica_parabola_pct": dif})
        tex.append([r["id"].replace("_", "\\_"), _n(sd[1], 4), _n(sd[2], 4), _n(sd[3], 4),
                    _n(dif, 1) + " %"])
    return pd.DataFrame(rows), _tex("lrrrr", ["Filmagem", "Reta (g)", "Parábola (g)", "Cúbica (g)",
                                              "Taxa cúbica vs parábola"], tex)


def tabela_orcamento(resultados: list[dict]) -> tuple[pd.DataFrame, str]:
    """Fontes de incerteza, faixa observada e tratamento: propagada, sistemática ou sensibilidade."""
    dif_mod = tabela_modelos(resultados)[0]["dif_cubica_parabola_pct"].tolist()
    res = [r["parabola"]["u_residuos_g"] for r in resultados]
    tax_rel = [r["taxa"]["u_taxa_g_s"] / r["taxa"]["taxa_g_s"] for r in resultados]
    per_rel = [r["periodo"]["erro_padrao_media_s"] / r["periodo"]["media_s"] for r in resultados]
    dif = [abs(r["cobertura"]["periodo_dentro_massa_s"] - r["periodo"]["media_s"]) for r in resultados
           if np.isfinite(r["cobertura"]["periodo_dentro_massa_s"])]
    rng = lambda v, c=2: f"{_n(min(v), c)} a {_n(max(v), c)}"
    l_mix = constantes.l_mistura_liquido_kj_kg()
    u_mix = 100 * constantes.incerteza_rel_l_mistura_liquido()
    linhas = [
        ["Balança (resolução)", "0,0001 g", "instrumental; desprezível"],
        ["Resíduos da parábola (g)", rng(res, 4), "propagada em u(r) e u(c)"],
        ["Incerteza relativa da taxa média (%)", rng([v * 100 for v in tax_rel], 1), "propagada em u(r)"],
        ["Erro padrão relativo do período (%)", rng([v * 100 for v in per_rel], 1), "propagada em u(τ) = s/√n"],
        ["Calor latente, água e isopropanol (%)", "0; 6,7", "propagada em L (NIST)"],
        ["Calor latente, mistura 70 % (kJ/kg)", f"{_n(l_mix, 0)} ± {_n(u_mix, 2)} %", "propagada em L (puros)"],
        ["Preparação da mistura (%/1 % de massa)", _n(100 * (constantes.l_puro_kj_kg(42.3, 46.069) - constantes.l_puro_kj_kg(44.0, 18.015)) * 0.01 / l_mix, 1),
         "sensibilidade; não propagada"],
        ["Calor latente, vapor no início (kJ/kg)", _n(constantes.l_mistura_vapor_inicio_kj_kg(), 0), "sensibilidade; não propagada"],
        ["Grau da curva (taxa média, %)", f"{_n(min(dif_mod), 1)} a {_n(max(dif_mod), 1)}",
         "sistemática de extração; não propagada"],
        ["Contagem dos mergulhos (s)", f"até {_n(max(dif))}" if dif else "--", "sensibilidade; não propagada"],
        ["Umidade (diferença entre líquidos em 19/10, %)", "7", "sistemática; não quantificada"],
        ["Temperatura da água (%/K)", "0,1", "sistemática; não propagada"],
        ["Termo-higrômetro", "±1 °C; ±5 %", "fabricante; não propagada"],
        ["Dependência entre ciclos", "--", "IC95 % otimista (Tabela 6)"],
    ]
    return pd.DataFrame(linhas, columns=["fonte", "valor", "tratamento"]), _tex(
        "lll", ["Fonte", "Valor", "Tratamento"], [list(x) for x in linhas])


def gravar_tabelas(resultados: list[dict], pasta_csv: Path, pasta_tex: Path) -> list[Path]:
    pasta_csv, pasta_tex = Path(pasta_csv), Path(pasta_tex)
    pasta_csv.mkdir(parents=True, exist_ok=True)
    pasta_tex.mkdir(parents=True, exist_ok=True)
    specs = {
        "parcial": tabela_parcial(),
        "condicoes": tabela_condicoes(resultados),
        "filmagens": tabela_filmagens(resultados),
        "taxa_curva": tabela_taxa_curva(resultados),
        "periodo": tabela_periodo(resultados),
        "parabola_exemplo": tabela_parabola_exemplo(resultados),
        "hipoteses": tabela_hipoteses(resultados),
        "K": tabela_K(resultados),
        "inclinacao_ciclos": tabela_inclinacao_ciclos(resultados),
        "orcamento": tabela_orcamento(resultados),
    }
    specs["hipoteses_ordem"] = (pd.DataFrame(), tabela_ordem_hipoteses(resultados))
    tend = tabela_tendencia(resultados)
    tend.to_csv(pasta_csv / "tendencia.csv", index=False)
    gravados = [pasta_csv / "tendencia.csv"]
    for nome, (df, tex) in specs.items():
        c = pasta_csv / f"{nome}.csv"
        if len(df):
            df.to_csv(c, index=False)
            gravados.append(c)
        t = pasta_tex / f"t_{nome}.tex"
        t.write_text(tex, encoding="utf-8")
        gravados.append(t)
    return gravados


def tabela_tendencia(resultados: list[dict]) -> pd.DataFrame:
    """Média dos períodos no terço inicial e no terço final de cada ensaio (CSV)."""
    rows = []
    for r in _ordenar(resultados):
        v = r["ciclos"]["periodo_s"].to_numpy(float)
        if v.size < 3:
            continue
        k = max(2, v.size // 3)
        ini, fim = float(v[:k].mean()), float(v[-k:].mean())
        rows.append({"filmagem": r["id"], "n_periodos": v.size, "terco_inicial_s": ini,
                     "terco_final_s": fim, "razao_final_inicial": fim / ini})
    return pd.DataFrame(rows)
