"""Períodos do ciclo: intervalos entre mergulhos consecutivos."""

from __future__ import annotations

import numpy as np
import pandas as pd

from final.constantes import t_critico_95

MIN_MERGULHOS_PARA_PERIODO: int = 2
MIN_PERIODOS_PARA_DESVIO: int = 2


def construir_ciclos(mergulhadas: pd.DataFrame) -> pd.DataFrame:
    """Períodos entre mergulhos consecutivos: colunas t_inicio_s, t_fim_s, periodo_s."""
    t = mergulhadas["tempo_seg"].to_numpy(dtype=float)
    if t.size < MIN_MERGULHOS_PARA_PERIODO:
        return pd.DataFrame({"t_inicio_s": [], "t_fim_s": [], "periodo_s": []})
    if np.any(np.diff(t) <= 0):
        raise ValueError("mergulhos devem ter tempos estritamente crescentes")
    return pd.DataFrame({"t_inicio_s": t[:-1], "t_fim_s": t[1:], "periodo_s": np.diff(t)})


def estatisticas_periodos(periodos_s: np.ndarray) -> dict:
    """n, média, desvio amostral, erro padrão da média e IC95% (t de Student, n − 1 g.l.)."""
    v = np.asarray(periodos_s, dtype=float)
    v = v[np.isfinite(v)]
    n = int(v.size)
    nan = float("nan")
    if n == 0:
        return {"n": 0, "media_s": nan, "desvio_padrao_s": nan, "erro_padrao_media_s": nan,
                "ic95_inf_s": nan, "ic95_sup_s": nan}
    media = float(v.mean())
    if n < MIN_PERIODOS_PARA_DESVIO:
        return {"n": n, "media_s": media, "desvio_padrao_s": nan, "erro_padrao_media_s": nan,
                "ic95_inf_s": nan, "ic95_sup_s": nan}
    desvio = float(v.std(ddof=1))
    erro = desvio / float(np.sqrt(n))
    meia = t_critico_95(n - 1) * erro
    return {"n": n, "media_s": media, "desvio_padrao_s": desvio, "erro_padrao_media_s": erro,
            "ic95_inf_s": media - meia, "ic95_sup_s": media + meia}
