"""Pacote compacto do histórico (Sprint 04) – roda no servidor do coletor.

Guarda, para cada ciclo, o status de cada ponto numa linha (1 = online, 0 = sem resposta, - = ausente),
mais os ciclos_*.csv e o coletor.log originais. Um mês de varreduras (~5 milhões de registros) cabe
em menos de 1 MB. Para voltar ao formato original: tratamento/restaurar_reduzido.py.

Uso: python3 ingestao/reduzir_historico.py [pasta_bruto] [saida.zip]
"""
import csv
import glob
import os
import sys
import zipfile


def main():
    bruto = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "dados", "bruto")
    saida = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "fb_reduzido.zip")
    os.chdir(bruto)
    pontos, ciclos = {}, {}
    for f in sorted(glob.glob("varredura_*.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            k = r["chave"]
            if k not in pontos:
                pontos[k] = (len(pontos), r["tipo"], r["olt"])
            c = ciclos.setdefault(r["ciclo_id"], [r["data_hora"], {}])
            c[1][pontos[k][0]] = "1" if r["status"] == "online" else "0"
    n = len(pontos)
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("pontos.csv", "idx,chave,tipo,olt\n" + "".join(f"{i},{k},{t},{o}\n" for k, (i, t, o) in pontos.items()))
        z.writestr("status_por_ciclo.csv", "ciclo_id,data_hora,bits\n" + "".join(
            f"{cid},{dh}," + "".join(st.get(i, "-") for i in range(n)) + "\n" for cid, (dh, st) in ciclos.items()))
        for f in sorted(glob.glob("ciclos_*.csv")) + ["coletor.log"]:
            z.write(f)
    print("pontos", n, "ciclos", len(ciclos), "zip", os.path.getsize(saida) // 1024, "KB")


if __name__ == "__main__":
    main()
