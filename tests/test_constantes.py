"""Constantes e estimativas do relatório parcial, com os valores conferidos."""

import pytest

from final import constantes as c


def test_calor_latente_puro_do_nist():
    assert c.l_puro_kj_kg(44.00, 18.015) == pytest.approx(2442.4, abs=0.05)
    assert c.l_puro_kj_kg(45.0, 60.095) == pytest.approx(748.8, abs=0.05)


def test_indices_da_tabela_do_parcial_batem_com_o_relatorio():
    assert c.indice_parcial(*c.PARCIAL_TABELA["agua"]) == pytest.approx(139457, abs=1)
    assert c.indice_parcial(*c.PARCIAL_TABELA["isopropanol"]) == pytest.approx(270432, abs=1)
    assert c.indice_parcial(*c.PARCIAL_TABELA["etanol"]) == pytest.approx(334829, abs=1)


def test_indice_da_mistura_como_no_parcial():
    # x_etanol = 0,48: 0,48·334829 + 0,52·139457 ≈ 2,3×10⁵
    assert c.indice_mistura_parcial() == pytest.approx(233236, abs=2)


def test_mistura_usa_referencia_do_parcial_e_incerteza_nao_estimada():
    p = c.propriedades_liquido("alcool 70%")
    assert p["L_kj_kg"] == pytest.approx(1375.5, abs=0.5)
    assert p["incerteza_L_relativa"] == pytest.approx(0.0044, abs=2e-4)


def test_liquido_desconhecido_levanta_erro_com_o_nome():
    with pytest.raises(ValueError, match="vinho"):
        c.propriedades_liquido("vinho")


def test_t_critico_e_unidades():
    assert c.t_critico_95(8) == pytest.approx(2.306, abs=1e-3)
    assert c.l_r_watts(1.0, 1.0) == pytest.approx(1.0)
