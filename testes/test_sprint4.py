"""Testes da Sprint 04 (01/12/2026): série principal no histórico completo, pacote compacto e grupos."""
import csv
import importlib.util
import io
import sys
import zipfile
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def carregar(nome, caminho):
    spec = importlib.util.spec_from_file_location(nome, BASE / caminho)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


vc = carregar("vc", "analise/verificar_coleta.py")
ev = carregar("ev", "analise/eventos.py")
rr = carregar("rr", "tratamento/restaurar_reduzido.py")


def ciclos(horas):
    return pd.DataFrame({"inicio": pd.to_datetime(horas)})


def test_reinicio_marca_ciclo_duplicado_e_mantem_os_demais():
    # coletor reinicia: último ciclo antigo 10:20:00, novo processo começa 10:21:30 (fase diferente)
    c = ciclos(["2026-11-06 10:10:00", "2026-11-06 10:15:00", "2026-11-06 10:20:00",
                "2026-11-06 10:21:30", "2026-11-06 10:26:30", "2026-11-06 10:31:30"])
    p = vc.serie_principal(c, 300)
    assert p.tolist() == [True, True, True, False, True, True]


def test_bloco_de_dois_coletores_fica_com_a_serie_que_continua():
    a = pd.date_range("2026-10-28 10:00:00", periods=20, freq="300s")       # série que para
    b = pd.date_range("2026-10-28 10:04:00", periods=40, freq="300s")       # série que continua
    c = ciclos(sorted(list(a) + list(b)))
    p = vc.serie_principal(c, 300)
    assert set(c.inicio[p]) == set(b)


def test_pacote_compacto_restaura_os_registros():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("pontos.csv", "idx,chave,tipo,olt\n0,P1,Unidade,olt 1\n1,P2,Câmera (ponto),olt 2\n")
        z.writestr("status_por_ciclo.csv", "ciclo_id,data_hora,bits\nc1,2026-11-01T10:00:00,10\nc2,2026-11-01T10:05:00,0-\n")
        z.writestr("ciclos_2026-11-01.csv", "ciclo_id,inicio,fim,pontos,responderam\n")
    pasta = BASE / "testes" / "_tmp_restaura"
    sys.argv = ["x", buf, str(pasta)]
    buf.seek(0); rr.main()
    linhas = list(csv.DictReader(open(pasta / "varredura_2026-11-01.csv", encoding="utf-8")))
    assert [(l["ciclo_id"], l["chave"], l["status"]) for l in linhas] == [
        ("c1", "P1", "online"), ("c1", "P2", "sem_resposta"), ("c2", "P1", "sem_resposta")]
    for f in pasta.iterdir():
        f.unlink()
    pasta.rmdir()


def test_queda_com_inicio_nao_observado_nao_forma_grupo():
    t = pd.Timestamp("2026-10-28 10:07:19")
    e = pd.DataFrame({"inicio": [t] * 3 + [t + pd.Timedelta(hours=5)] * 3, "olt": "OLT 03", "porta_gpon": 2.0,
                      "marca": ["inicio_nao_observado"] * 3 + [""] * 3})
    evg = e[~e.marca.str.contains("inicio_nao")]
    g = ev.agrupar_massa(evg)
    assert len(g) == 1 and g[0]["inicio"] == t + pd.Timedelta(hours=5)
