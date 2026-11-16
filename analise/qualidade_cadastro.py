"""Comparação da qualidade do cadastro original x cadastro integrado (critério CS02).

Uso: python analise/qualidade_cadastro.py
Os mesmos critérios são aplicados às duas versões, só para os pontos de rede (unidade, câmera, Wi-Fi):
    Q1 chave única (IP de gerência presente e sem repetição)
    Q2 OLT identificada (OLT 01 a OLT 06; "olt x" não conta)
    Q3 porta GPON preenchida
    Q4 coordenadas preenchidas
    Q5 vínculo com o mapa conferido (o ponto citado existe no KMZ)
    Q6 OLT do mapa igual à OLT da planilha (sem divergência)
No original, Q5 e Q6 não podem ser conferidos (não há vínculo nem comparação), então contam como não atendidos.
Saída agregada: dados/tratado/comparacao_cs02.csv
"""
import re
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DADOS, TRAT = BASE / "dados", BASE / "dados" / "tratado"
TIPOS = ("unidade", "camera", "wifi")


def tipo(v):
    v = str(v).lower()
    return "unidade" if v.startswith("unidade") else "wifi" if "wi-fi" in v else "camera" if "câmera" in v else "outro"


def main():
    a = pd.read_excel(DADOS / "PANA_atualizado.xlsx", sheet_name="ACCESS")
    a = a[a["Tipo"].map(tipo).isin(TIPOS)]
    ip = a["IP gerência"].astype(str).str.strip()
    orig = pd.DataFrame({
        "Q1": a["IP gerência"].notna() & ~ip.duplicated(keep=False),
        "Q2": a["OLT"].astype(str).str.contains(r"[1-6]", regex=True),
        "Q3": a["GPON"].notna(),
        "Q4": a["Latitude"].notna() & a["Longitude"].notna(),
        "Q5": False, "Q6": False})
    c = pd.read_csv(TRAT / "cadastro_pontos.csv"); c = c[c["tipo"].isin(TIPOS)]
    mapa = set(pd.read_csv(TRAT / "mapa_pontos.csv")["nome"].astype(str).str.strip().str.upper())
    trat = pd.DataFrame({
        "Q1": ~c["chave"].duplicated(keep=False),
        "Q2": c["olt"].notna(), "Q3": c["porta_gpon"].notna(),
        "Q4": ~c["sem_coordenadas"],
        "Q5": c["ponto_mapa"].notna() & c["ponto_mapa"].astype(str).str.strip().str.upper().isin(mapa),
        "Q6": c["olt"].notna() & ~c["divergencia_olt_mapa"]})
    linhas = []
    for nome, d in (("original", orig), ("integrado", trat)):
        r = {"versao": nome, "registros": len(d)}
        for q in d.columns:
            r[q + "_pct"] = round(100 * d[q].mean(), 1)
        r["Q1a4_pct"] = round(100 * d[["Q1", "Q2", "Q3", "Q4"]].all(axis=1).mean(), 1)
        r["Q1a6_pct"] = round(100 * d.all(axis=1).mean(), 1)
        r["Q1a6_n"] = int(d.all(axis=1).sum())
        linhas.append(r)
    out = pd.DataFrame(linhas).set_index("versao").T
    out.to_csv(TRAT / "comparacao_cs02.csv")
    print(out.to_string())


if __name__ == "__main__":
    main()
