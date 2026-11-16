"""Extração do mapa da rede (KMZ) para a camada tratada (card C05) e vínculo com o cadastro (C06).

Uso: python tratamento/extrair_kmz.py [dados/mapa.kmz]
Saída (dados/tratado/, fora do Git):
    mapa_pontos.csv    pontos do mapa (nome, pasta, lat, lon)
    mapa_trechos.csv   trechos de cabo (nome, pasta, nº de vértices, comprimento em metros)
    resumo_kmz.csv     números agregados
Leitura apenas: o KMZ original não é alterado. As fotos dentro do KMZ são ignoradas.
"""
import math
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
TRAT = BASE / "dados" / "tratado"
NS = "{http://www.opengis.net/kml/2.2}"


def dist_m(a, b):
    (lo1, la1), (lo2, la2) = a, b
    r = 6371000; f1, f2 = math.radians(la1), math.radians(la2)
    d = math.sin((f2 - f1) / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * r * math.asin(math.sqrt(d))


def coords(txt):
    out = []
    for c in (txt or "").split():
        p = c.split(",")
        if len(p) >= 2:
            out.append((float(p[0]), float(p[1])))
    return out


def ler(kmz):
    z = zipfile.ZipFile(kmz)
    raiz = ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith(".kml"))))
    pontos, trechos = [], []

    def anda(no, pasta):
        for f in no:
            tag = f.tag.replace(NS, "")
            if tag in ("Folder", "Document"):
                nome = (f.findtext(NS + "name") or "").strip()
                anda(f, f"{pasta}/{nome}" if pasta else nome)
            elif tag == "Placemark":
                nome = (f.findtext(NS + "name") or "").strip()
                pt = f.find(f".//{NS}Point/{NS}coordinates")
                ln = f.findall(f".//{NS}LineString/{NS}coordinates")
                if pt is not None:
                    c = coords(pt.text)
                    if c:
                        pontos.append({"nome": nome, "pasta": pasta, "lon": c[0][0], "lat": c[0][1]})
                for l in ln:
                    c = coords(l.text)
                    trechos.append({"nome": nome, "pasta": pasta, "vertices": len(c),
                                    "comprimento_m": round(sum(dist_m(c[i], c[i + 1]) for i in range(len(c) - 1)), 1)})
    anda(raiz, "")
    return pd.DataFrame(pontos), pd.DataFrame(trechos)


def main(kmz=BASE / "dados" / "mapa.kmz"):
    TRAT.mkdir(parents=True, exist_ok=True)
    p, t = ler(kmz)
    p.to_csv(TRAT / "mapa_pontos.csv", index=False); t.to_csv(TRAT / "mapa_trechos.csv", index=False)
    cad = pd.read_csv(TRAT / "cadastro_pontos.csv")
    nomes = set(p["nome"].str.strip().str.upper())
    com_ref = cad["ponto_mapa"].notna()
    achou = cad["ponto_mapa"].astype(str).str.strip().str.upper().isin(nomes) & com_ref
    res = {"placemarks_ponto": len(p), "trechos_cabo": len(t),
           "comprimento_total_km": round(t["comprimento_m"].sum() / 1000, 1),
           "pastas": p["pasta"].nunique(),
           "cadastro_com_referencia_ao_mapa": int(com_ref.sum()),
           "referencia_encontrada_no_kmz": int(achou.sum()),
           "referencia_nao_encontrada": int((com_ref & ~achou).sum())}
    pd.Series(res).to_csv(TRAT / "resumo_kmz.csv", header=["valor"])
    print(pd.Series(res).to_string())


if __name__ == "__main__":
    main(*(Path(x) for x in sys.argv[1:2]))
