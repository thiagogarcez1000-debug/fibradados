"""Conciliação da metragem do mapa (feedback da Sprint 03) – por que a proposta tinha ~396 km e
1.621 trechos e a extração da Sprint 03 deu 592,3 km e 1.625 trechos.

Uso: python tratamento/conciliar_kmz.py [dados/mapa.kmz]
Saída: dados/tratado/conciliacao_kmz.csv (por pasta) e resumo no terminal.
Mesmo cálculo de extensão do extrair_kmz.py (soma das distâncias de haversine entre vértices).
Dois trechos são a mesma geometria quando têm os mesmos vértices (6 casas decimais), em qualquer sentido.
"""
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extrair_kmz as E  # noqa: E402

BASE = Path(__file__).resolve().parents[1]


def trechos(kmz):
    z = zipfile.ZipFile(kmz)
    raiz = ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith(".kml"))))
    out = []

    def anda(no, pasta):
        for f in no:
            tag = f.tag.replace(E.NS, "")
            if tag in ("Folder", "Document"):
                nome = (f.findtext(E.NS + "name") or "").strip()
                anda(f, f"{pasta}/{nome}" if pasta else nome)
            elif tag == "Placemark":
                for l in f.findall(f".//{E.NS}LineString/{E.NS}coordinates"):
                    c = E.coords(l.text)
                    g = tuple((round(x, 6), round(y, 6)) for x, y in c)
                    out.append({"pasta": "/".join(pasta.split("/")[1:4]), "nome": (f.findtext(E.NS + "name") or "").strip(),
                                "km": sum(E.dist_m(c[i], c[i + 1]) for i in range(len(c) - 1)) / 1000, "geo": min(g, g[::-1])})
    anda(raiz, "")
    return pd.DataFrame(out)


def main():
    kmz = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "dados" / "mapa.kmz"
    t = trechos(kmz)
    t["repetido"] = t.duplicated("geo")                       # 2ª, 3ª... ocorrência da mesma geometria
    por = t.groupby("pasta").agg(trechos=("km", "size"), km=("km", "sum"),
                                 repetidos=("repetido", "sum"), km_repetido=("km", lambda s: t.loc[s.index][t.loc[s.index, "repetido"]].km.sum()))
    por = por.round(1).reset_index()
    por.to_csv(BASE / "dados" / "tratado" / "conciliacao_kmz.csv", index=False)
    u = t[~t.repetido]
    print(por.to_string(index=False))
    print(f"\nTOTAL extraído: {len(t)} trechos, {t.km.sum():.1f} km")
    print(f"Geometrias repetidas: {int(t.repetido.sum())} trechos, {t[t.repetido].km.sum():.1f} km")
    print(f"Rede sem repetição: {len(u)} trechos, {u.km.sum():.1f} km")
    a = t[t.pasta.str.startswith("PANA_001")]
    print(f"Só PANA_001 (As Built): {len(a)} trechos, {a.km.sum():.1f} km")


if __name__ == "__main__":
    main()
