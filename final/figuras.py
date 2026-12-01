"""Figuras do relatório. Tamanho 16 × 9 cm (limite do modelo do professor).

- mergulhos: ângulo com os mergulhos anotados (critério de contagem; um ensaio).
- massa_unida: massa e curva ajustada (parábola), um painel por dia.
- taxa_curva_unida: taxa instantânea ao longo do ensaio, com incerteza, um painel por dia.
- relacao_unida: período médio × L·r por ensaio (log–log), com a previsão −1.
- ciclos_unida: período de cada ciclo × L·r no instante do ciclo (log–log), por líquido.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.ticker import FormatStrFormatter, LogLocator

from final.massa import taxa_em

DPI = 200
LARGURA_CM, ALTURA_CM = 16.0, 9.0
FONTE = 7
COR = {"agua": "C0", "alcool 70%": "C1", "alcool 99%": "C2"}
ROTULO = {"agua": "água", "alcool 70%": "etanol 70 %", "alcool 99%": "isopropanol 99 %"}
DIAS = ["2026-10-19", "2026-10-26", "2026-11-09"]
ROTULO_DATA = {d: f"{d[8:10]}/{d[5:7]}/{d[:4]}" for d in DIAS}
MARCA = {"2026-10-19": "o", "2026-10-26": "s", "2026-11-09": "^"}


def _fig(colunas: int = 1, linhas: int = 1):
    fig = Figure(figsize=(LARGURA_CM / 2.54, ALTURA_CM / 2.54), constrained_layout=True)
    FigureCanvasAgg(fig)
    eixos = [fig.add_subplot(linhas, colunas, i + 1) for i in range(colunas * linhas)]
    for e in eixos:
        e.tick_params(labelsize=FONTE)
    return fig, eixos


def _salvar(fig, caminho: Path) -> Path:
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=DPI)
    return caminho


def _legenda_comum(fig, eixos) -> None:
    handles = {}
    for e in eixos:
        for h, l in zip(*e.get_legend_handles_labels()):
            handles.setdefault(l, h)
    fig.legend(list(handles.values()), list(handles.keys()), loc="outside lower center", ncol=3,
               fontsize=FONTE - 1, frameon=False)


def mergulhos(tracker, mergulhos_df, id_: str, caminho: Path) -> Path:
    fig, (e,) = _fig()
    e.plot(tracker["tempo_seg"], tracker["angulo_deg"], color="0.4", linewidth=0.5, label="ângulo (Tracker)")
    e.scatter(mergulhos_df["tempo_seg"], mergulhos_df["angulo_deg"], color="C3", s=10, zorder=3,
              label=f"mergulhos anotados (n = {len(mergulhos_df)})")
    e.set_title(id_, fontsize=FONTE + 1)
    e.set_xlabel("tempo (s)", fontsize=FONTE)
    e.set_ylabel("ângulo (°)", fontsize=FONTE)
    e.legend(fontsize=FONTE - 1, loc="best")
    return _salvar(fig, caminho)


def massa_unida(resultados: list[dict], caminho: Path) -> Path:
    fig, eixos = _fig(3, 1)
    for e, dia in zip(eixos, DIAS):
        for r in [x for x in resultados if x["dia"] == dia]:
            t = r["massa"]["tempo_seg"].to_numpy(float)
            y = r["massa"]["massa_g"].to_numpy(float)
            grade = np.linspace(t.min(), t.max(), 80)
            c = r["parabola"]["coef"]
            cor = COR[r["liquido"]]
            e.scatter(t, y, s=3, color=cor)
            if r["parabola"]["status"] == "ok":
                e.plot(grade, c[0] + c[1] * grade + c[2] * grade**2, color=cor, linewidth=1.0, label=ROTULO[r["liquido"]])
        e.set_title("\n".join([ROTULO_DATA[dia]] + [
            f"{ROTULO[r['liquido']]}: {r['taxa']['taxa_g_s'] * 60:.4f} g/min"
            for r in sorted([x for x in resultados if x["dia"] == dia], key=lambda x: list(ROTULO).index(x["liquido"]))]),
            fontsize=FONTE - 1)
        e.set_xlabel("tempo (s)", fontsize=FONTE - 1)
    eixos[0].set_ylabel("massa (g)", fontsize=FONTE - 1)
    _legenda_comum(fig, eixos)
    return _salvar(fig, caminho)


def taxa_curva_unida(resultados: list[dict], caminho: Path) -> Path:
    fig, eixos = _fig(3, 1)
    for e, dia in zip(eixos, DIAS):
        for r in [x for x in resultados if x["dia"] == dia]:
            if r["parabola"]["status"] != "ok":
                continue
            t0, t1 = r["parabola"]["t0"], r["parabola"]["t1"]
            grade = np.linspace(t0, t1, 80)
            tx = np.array([taxa_em(r["parabola"], t)["taxa_g_s"] for t in grade]) * 60.0
            u = np.array([taxa_em(r["parabola"], t)["u_taxa_g_s"] for t in grade]) * 60.0
            cor = COR[r["liquido"]]
            e.plot(grade, tx, color=cor, linewidth=1.0, label=ROTULO[r["liquido"]])
            e.fill_between(grade, tx - u, tx + u, color=cor, alpha=0.2, linewidth=0)
        e.set_title(ROTULO_DATA[dia], fontsize=FONTE)
        e.set_xlabel("tempo (s)", fontsize=FONTE - 1)
    eixos[0].set_ylabel("taxa instantânea (g/min)", fontsize=FONTE - 1)
    _legenda_comum(fig, eixos)
    return _salvar(fig, caminho)


def _log(e):
    e.set_xscale("log")
    e.set_yscale("log")
    for escala in (e.xaxis, e.yaxis):
        escala.set_major_locator(LogLocator(subs=(1.0, 2.0, 5.0)))
        escala.set_minor_locator(LogLocator(subs=np.arange(2, 10), numticks=20))
    e.xaxis.set_major_formatter(FormatStrFormatter("%.2f"))
    e.yaxis.set_major_formatter(FormatStrFormatter("%.0f"))
    e.xaxis.set_minor_formatter(FormatStrFormatter(""))
    e.yaxis.set_minor_formatter(FormatStrFormatter(""))


def relacao_unida(resultados: list[dict], caminho: Path) -> Path:
    fig, (e,) = _fig()
    pts = [r for r in resultados if np.isfinite(r["periodo"]["media_s"]) and np.isfinite(r["lr"]["L_r_W"])]
    for r in pts:
        ur = r["lr"]["u_L_r_W"] if np.isfinite(r["lr"]["u_L_r_W"]) else 0.0
        e.errorbar(r["lr"]["L_r_W"], r["periodo"]["media_s"], xerr=ur if ur > 0 else None,
                   yerr=r["periodo"]["erro_padrao_media_s"], fmt=MARCA[r["dia"]], color=COR[r["liquido"]],
                   markersize=3, capsize=2, linewidth=0.7)
    if len(pts) >= 2:
        xs = np.array([r["lr"]["L_r_W"] for r in pts])
        ys = np.array([r["periodo"]["media_s"] for r in pts])
        k = float(np.exp(np.mean(np.log(ys * xs))))
        g = np.geomspace(xs.min() * 0.85, xs.max() * 1.15, 40)
        e.plot(g, k / g, "--", color="0.5", linewidth=0.8)
    _log(e)
    leg = [Line2D([], [], marker="o", color=COR[l], linestyle="", label=ROTULO[l]) for l in COR]
    leg += [Line2D([], [], marker=MARCA[d], color="0.2", linestyle="", label=ROTULO_DATA[d][:5]) for d in DIAS]
    e.legend(handles=leg, fontsize=FONTE - 1, loc="lower left", ncol=2)
    e.set_xlabel("L·r (W)", fontsize=FONTE)
    e.set_ylabel("período médio τ (s)", fontsize=FONTE)
    return _salvar(fig, caminho)


def ciclos_unida(resultados: list[dict], caminho: Path) -> Path:
    fig, (e,) = _fig()
    xs_all, ys_all = [], []
    for r in resultados:
        c = r["curva"].dropna(subset=["L_r_W"])
        c = c[(c["L_r_W"] > 0) & (c["periodo_s"] > 0)]
        if c.empty:
            continue
        e.scatter(c["L_r_W"], c["periodo_s"], s=5, color=COR[r["liquido"]], marker=MARCA[r["dia"]], alpha=0.8)
        xs_all += list(c["L_r_W"]); ys_all += list(c["periodo_s"])
    if len(xs_all) >= 2:
        xs, ys = np.array(xs_all), np.array(ys_all)
        k = float(np.exp(np.mean(np.log(ys * xs))))
        g = np.geomspace(xs.min() * 0.85, xs.max() * 1.15, 40)
        e.plot(g, k / g, "--", color="0.5", linewidth=0.8)
    _log(e)
    leg = [Line2D([], [], marker="o", color=COR[l], linestyle="", label=ROTULO[l]) for l in COR]
    leg += [Line2D([], [], marker=MARCA[d], color="0.2", linestyle="", label=ROTULO_DATA[d][:5]) for d in DIAS]
    e.legend(handles=leg, fontsize=FONTE - 1, loc="lower left", ncol=2)
    e.set_xlabel("L·r no instante do ciclo (W)", fontsize=FONTE)
    e.set_ylabel("período τ do ciclo (s)", fontsize=FONTE)
    return _salvar(fig, caminho)


def periodo_unida(resultados: list[dict], caminho: Path) -> Path:
    """Período de cada ciclo ao longo do ensaio, um painel por dia, uma curva por líquido."""
    fig, eixos = _fig(3, 1)
    for e, dia in zip(eixos, DIAS):
        for r in [x for x in resultados if x["dia"] == dia]:
            c = r["ciclos"]
            meio = (c["t_inicio_s"] + c["t_fim_s"]) / 2
            e.plot(meio, c["periodo_s"], "o-", markersize=2, linewidth=0.7, color=COR[r["liquido"]],
                   label=ROTULO[r["liquido"]])
        e.set_title(ROTULO_DATA[dia], fontsize=FONTE)
        e.set_xlabel("tempo do ciclo (s)", fontsize=FONTE - 1)
    eixos[0].set_ylabel("período τ (s)", fontsize=FONTE - 1)
    _legenda_comum(fig, eixos)
    return _salvar(fig, caminho)
