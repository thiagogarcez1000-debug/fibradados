"""Testes da reconstrução de eventos (CS03a) e do agrupamento de quedas em massa (CS04a e CS04b).

Séries sintéticas com resposta conhecida; não usam dados da rede, exceto o CS04a, que lê a lista
real das 66 ONUs do incidente de 06/10/2026 e só roda no computador da TI (dados fora do Git).
Uso: python -m pytest -q testes/test_eventos.py
"""
import sys
from pathlib import Path

import pandas as pd
import pytest

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "analise"))
from eventos import agrupar_massa, reconstruir  # noqa: E402

T0 = pd.Timestamp("2026-11-01 00:00")


def serie(estados, lacunas=()):
    """estados: string com '1' (respondeu) e '0' (sem resposta), um por ciclo de 5 min.
    lacunas: índices de ciclos não gravados (sem_coleta)."""
    h, o = [], []
    for i, s in enumerate(estados):
        if i in lacunas:
            continue
        h.append(T0 + pd.Timedelta(minutes=5 * i)); o.append(s == "1")
    return h, o


def test_falha_isolada_nao_abre_evento():
    ev, on, obs = reconstruir(*serie("1110111"))
    assert ev == [] and (on, obs) == (6, 7)


def test_queda_simples_duracao_exata():
    ev, on, obs = reconstruir(*serie("11" + "0" * 6 + "11"))
    assert len(ev) == 1 and ev[0]["completo"]
    assert ev[0]["duracao_min"] == 30                     # 6 ciclos de 5 min
    assert abs(100 * on / obs - 40.0) <= 0.5              # disponibilidade dentro de ±0,5 p.p.


def test_duas_quedas_contadas_separadamente():
    ev, _, _ = reconstruir(*serie("1001110001"))
    assert [e["duracao_min"] for e in ev] == [10, 15]


def test_evento_aberto_e_inicio_nao_observado_ficam_fora_do_mttr():
    ev, _, _ = reconstruir(*serie("0011100"))
    assert [e["marca"] for e in ev] == ["inicio_nao_observado", "aberto"]
    assert not any(e["completo"] for e in ev)


def test_lacuna_curta_dentro_do_evento_e_descontada():
    ev, _, obs = reconstruir(*serie("1100000011", lacunas={4}))
    assert ev[0]["marca"] == "com_lacuna" and ev[0]["duracao_min"] == 25   # 30 min menos 5 de lacuna
    assert obs == 9                                                          # sem_coleta fora do denominador


def test_lacuna_longa_encerra_como_fim_nao_observado():
    ev, _, _ = reconstruir(*serie("11000" + "0" * 7 + "11", lacunas=set(range(4, 11))))
    assert "fim_nao_observado" in ev[0]["marca"] and not ev[0]["completo"]


def _eventos(lista):
    return pd.DataFrame([{"inicio": T0 + pd.Timedelta(minutes=m), "olt": o, "porta_gpon": p} for m, o, p in lista])


def test_cs04b_simulacao_66_onus_na_janela_de_10_min():
    """Cenário do incidente de 06/10: 32 ONUs na porta 7 e 34 na porta 8 da OLT 02, quedas espalhadas em 8 min,
    mais quedas isoladas em outras portas. A regra deve formar só os dois grupos certos."""
    lista = [(i % 9, "OLT 02", 7) for i in range(32)] + [(i % 9, "OLT 02", 8) for i in range(34)]
    lista += [(3, "OLT 02", 2), (40, "OLT 05", 1), (4, "OLT 03", 7)]
    g = agrupar_massa(_eventos(lista))
    assert sorted((x["olt"], x["porta_gpon"], x["pontos"]) for x in g) == [("OLT 02", 7, 32), ("OLT 02", 8, 34)]


def test_quedas_fora_da_janela_nao_se_juntam():
    g = agrupar_massa(_eventos([(0, "OLT 01", 3), (20, "OLT 01", 3), (40, "OLT 01", 3)]))
    assert g == []


AFETADOS = BASE / "dados" / "OLT02_GPON7-8_afetados.xlsx"


@pytest.mark.skipif(not AFETADOS.exists(), reason="lista real só existe no computador da TI")
def test_cs04a_composicao_com_a_lista_real_das_66_onus():
    a = pd.read_excel(AFETADOS, sheet_name=0)
    lista = [(0, "OLT 02", int(str(p).replace("GPON", ""))) for p in a["Porta"]]
    g = agrupar_massa(_eventos(lista))
    assert len(a) == 66
    assert {(x["olt"], x["porta_gpon"]) for x in g} == {("OLT 02", 7), ("OLT 02", 8)}
    assert sum(x["pontos"] for x in g) == 66
