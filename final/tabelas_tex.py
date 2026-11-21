"""Exporta as tabelas do relatório em LaTeX a partir dos resultados gerados pelo pipeline.

Não recalcula nada: lê os CSV em ``final/resultados`` e escreve fragmentos de tabela
(``tabular``) para serem incluídos com \\input no relatório. Assim, os números do
relatório vêm diretamente dos arquivos de resultado.

Uso (a partir da raiz do repositório):
    python -m final.tabelas_tex --resultados final/resultados --saida <pasta_do_relatorio>/tabelas
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ROTULO_LIQUIDO = {"agua": "água", "alcool 70%": "álcool 70\\%", "alcool 99%": "álcool 99\\%"}
ROTULO_DIA = {"2026-10-19": "19/10", "2026-10-26": "26/10", "2026-11-09": "09/11"}


def _num(x: float, casas: int = 2) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def _escape(texto: str) -> str:
    return str(texto).replace("%", "\\%").replace("_", "\\_")


def _tabular(colunas: str, cabecalho: list[str], linhas: list[list[str]]) -> str:
    saida = [f"\\begin{{tabular}}{{{colunas}}}", "\\toprule", " & ".join(cabecalho) + " \\\\", "\\midrule"]
    saida += [" & ".join(linha) + " \\\\" for linha in linhas]
    saida += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(saida) + "\n"


def tabela_condicoes(resultados: Path, metadados: Path) -> str:
    meta = pd.read_csv(metadados)
    linhas = []
    for _, m in meta.sort_values(["dia", "liquido"]).iterrows():
        r = pd.read_csv(resultados / m["id"] / "resumo.csv").set_index("grandeza")["valor"]
        linhas.append([ROTULO_DIA[m["dia"]], ROTULO_LIQUIDO[m["liquido"]], m["hora_inicio_video"][:5],
                       _num(float(r["temperatura_c"]), 1), f"{float(r['umidade_pct']):.0f}",
                       m["caixa_balanca"], "\\texttt{" + _escape(m["id"]) + "}"])
    return _tabular("llccccl", ["Dia", "Líquido", "Início (h)", "T (\\textdegree C)", "UR (\\%)", "Caixa", "Filmagem"], linhas)


def tabela_filmagens(resultados: Path) -> str:
    linhas = []
    for pasta in sorted(p for p in resultados.iterdir() if p.is_dir() and p.name != "comparacao"):
        r = pd.read_csv(pasta / "resumo.csv").set_index("grandeza")["valor"]
        linhas.append([
            "\\texttt{" + _escape(pasta.name) + "}", ROTULO_LIQUIDO[r["liquido"]], ROTULO_DIA[r["dia"]],
            str(int(float(r["n_ciclos"]))),
            f"{_num(float(r['periodo_media_s']))} [{_num(float(r['periodo_ic95_inf_s']))}; {_num(float(r['periodo_ic95_sup_s']))}]",
            f"{_num(float(r['massa_taxa_g_min']), 4)} [{_num(float(r['massa_taxa_ic95_inf_g_min']), 4)}; {_num(float(r['massa_taxa_ic95_sup_g_min']), 4)}]",
            f"{_num(float(r['L_r_W']), 3)} [{_num(float(r['L_r_ic95_inf_W']), 3)}; {_num(float(r['L_r_ic95_sup_W']), 3)}]",
        ])
    return _tabular("llcrrll", ["Filmagem", "Líquido", "Dia", "Ciclos", "$\\tau$ médio (s) [IC95\\%]",
                                "Taxa (g/min) [IC95\\%]", "$L\\cdot r$ (W) [IC95\\%]"], linhas)


def tabela_hipoteses(resultados: Path) -> str:
    linhas = []
    for dia in sorted(ROTULO_DIA):
        h = pd.read_csv(resultados / "comparacao" / "por_dia" / dia / "hipoteses_dia.csv").iloc[0]
        ordem = (h["ordem_tau_observada_crescente"].replace("alcool 99%", "álcool 99\\%")
                 .replace("alcool 70%", "álcool 70\\%").replace("agua", "água").replace(" < ", " $<$ "))
        linhas.append([ROTULO_DIA[dia], ordem,
                       "sim" if h["ordem_observada_coincide_com_H2_prevista"] else "não",
                       "sim" if h["ordem_observada_coincide_com_L_r_previsto"] else "não",
                       _num(float(h["inclinacao_log_tau_vs_log_L_r"]))])
    return _tabular("lllll", ["Dia", "Ordem observada de $\\tau$ (crescente)", "H2", "$L\\cdot r$",
                             "Inclinação log--log"], linhas)


def tabela_razao_agua_99(resultados: Path) -> str:
    r = pd.read_csv(resultados / "comparacao" / "entre_dias" / "razao_agua_99.csv")
    linhas = [[ROTULO_DIA[d], _num(x), _num(p), _num(t), _num(o)] for d, x, p, t, o in zip(
        r["dia"], r["razao_tau_observada"], r["razao_prevista_por_L_r"],
        r["razao_prevista_so_pela_taxa"], r["observada_sobre_prevista_L_r"])]
    return _tabular("lcccc", ["Dia", "$\\tau_{\\text{água}}/\\tau_{\\text{álcool 99\\%}}$",
                              "Previsto por $L\\cdot r$", "Previsto só pela taxa",
                              "Observado / previsto por $L\\cdot r$"], linhas)


def tabela_janelas_resumo(resultados: Path) -> str:
    p = pd.read_csv(resultados / "comparacao" / "entre_dias" / "pares_janela.csv")
    p["liq"] = p["liquido"].map(ROTULO_LIQUIDO)
    g = p.groupby(["liq", "janela"]).agg(tau=("tau_media_s", "mean"), tau_dp=("tau_media_s", "std"),
                                          taxa=("taxa_g_min", "mean"), lr=("L_r_W", "mean"),
                                          n=("n_ciclos", "mean")).reset_index()
    linhas = [[r.liq, str(int(r.janela)), _num(r.n, 1), _num(r.tau), _num(r.tau_dp), _num(r.taxa, 4), _num(r.lr, 3)]
              for r in g.itertuples()]
    return _tabular("llrrrrr", ["Líquido", "Janela", "Ciclos (média)", "$\\tau$ média (s)",
                                "dp entre filmagens", "Taxa média (g/min)", "$L\\cdot r$ médio (W)"], linhas)


def tabela_janelas_completo(resultados: Path) -> str:
    p = pd.read_csv(resultados / "comparacao" / "entre_dias" / "pares_janela.csv")
    precisao = pd.read_csv(resultados / "comparacao" / "entre_dias" / "analise_janelas" / "precisao_janelas.csv")
    p = p.merge(precisao[["id", "janela", "taxa_meia_relativa_ic95"]], on=["id", "janela"])
    linhas = []
    for ident, g in p.groupby("id", sort=False):
        g = g.sort_values("janela")
        t1 = g["tau_media_s"].iloc[0]
        for r in g.itertuples():
            linhas.append(["\\texttt{" + _escape(ident) + "}", str(int(r.janela)), str(int(r.n_ciclos)),
                           f"{_num(r.tau_media_s)} [{_num(r.tau_ic95_inf_s)}; {_num(r.tau_ic95_sup_s)}]",
                           _num(r.taxa_g_min, 4), f"{_num(r.taxa_meia_relativa_ic95 * 100, 0)}\\%",
                           _num(r.L_r_W, 3), _num(r.tau_media_s / t1, 2)])
    return _tabular("llcrrrrr", ["Filmagem", "Janela", "Ciclos", "$\\tau$ (s) [IC95\\%]", "Taxa (g/min)",
                                 "IC95\\% relativo da taxa", "$L\\cdot r$ (W)", "$\\tau$/$\\tau_1$"], linhas)


def tabela_efeitos(resultados: Path) -> str:
    e = pd.read_csv(resultados / "comparacao" / "entre_dias" / "analise_janelas" / "efeitos_fixos.csv")
    linhas = [[_escape(r.escopo).replace("τ", "$\\tau$").replace("·", "$\\cdot$"), _num(r.inclinacao),
               _num(r.ic95_inf), _num(r.ic95_sup), str(int(r.n)), str(int(r.gl))] for r in e.itertuples()]
    return _tabular("lrrrrr", ["Escopo", "Inclinação", "IC95\\% inf.", "IC95\\% sup.", "$n$", "g.l."], linhas)


def tabela_razoes_intra(resultados: Path) -> str:
    r = pd.read_csv(resultados / "comparacao" / "entre_dias" / "analise_janelas" / "razoes_intra.csv")
    linhas = [["\\texttt{" + _escape(x.id) + "}", ROTULO_LIQUIDO[x.liquido], _num(x.razao_taxa_j3_j1),
               _num(x.razao_Lr_j3_j1), _num(x.razao_tau_observada_j3_j1), _num(x.razao_tau_prevista_j3_j1),
               _num(x.obs_sobre_prev)] for x in r.itertuples()]
    return _tabular("llrrrrr", ["Filmagem", "Líquido", "Taxa$_3$/Taxa$_1$", "$L\\cdot r_3$/$L\\cdot r_1$",
                                "$\\tau_3$/$\\tau_1$ obs.", "$\\tau_3$/$\\tau_1$ prev.", "Obs./prev."], linhas)


def tabela_constancia_K(resultados: Path) -> str:
    k = pd.read_csv(resultados / "comparacao" / "entre_dias" / "analise_janelas" / "constancia_K.csv")
    linhas = [["\\texttt{" + _escape(x.id) + "}", _num(x.K_media), _num(x.K_cv)] for x in k.itertuples()]
    return _tabular("lrr", ["Filmagem", "$K$ médio (s$\\cdot$W)", "CV dentro da filmagem"], linhas)


TABELAS = {
    "t_condicoes.tex": lambda res, meta: tabela_condicoes(res, meta),
    "t_filmagens.tex": lambda res, meta: tabela_filmagens(res),
    "t_hipoteses.tex": lambda res, meta: tabela_hipoteses(res),
    "t_razao_agua_99.tex": lambda res, meta: tabela_razao_agua_99(res),
    "t_janelas_resumo.tex": lambda res, meta: tabela_janelas_resumo(res),
    "t_janelas_completo.tex": lambda res, meta: tabela_janelas_completo(res),
    "t_efeitos.tex": lambda res, meta: tabela_efeitos(res),
    "t_razoes_intra.tex": lambda res, meta: tabela_razoes_intra(res),
    "t_constancia_K.tex": lambda res, meta: tabela_constancia_K(res),
}


def exportar(resultados: Path, metadados: Path, saida: Path) -> list[Path]:
    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    gravados = []
    for nome, funcao in TABELAS.items():
        destino = saida / nome
        destino.write_text(funcao(resultados, metadados), encoding="utf-8")
        gravados.append(destino)
    return gravados


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Exporta tabelas LaTeX do relatório a partir dos resultados.")
    parser.add_argument("--resultados", type=Path, default=Path("final/resultados"))
    parser.add_argument("--metadados", type=Path, default=Path("final/metadados_filmagens.csv"))
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args(argv)
    gravados = exportar(args.resultados, args.metadados, args.saida)
    print(f"{len(gravados)} tabela(s) gravada(s) em {args.saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
