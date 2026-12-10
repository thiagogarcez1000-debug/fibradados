"""Restaura a camada bruta a partir do pacote compacto gerado no servidor (reduzir.py, Sprint 04).

O pacote guarda, para cada ciclo, o status de cada ponto (1 = online, 0 = sem resposta, - = ausente)
e os arquivos ciclos_*.csv e coletor.log originais. Aqui ele volta ao formato varredura_AAAA-MM-DD.csv
usado pelos scripts de análise. Não se perde nada usado nas análises; só o tempo de resposta (rtt_ms),
que nenhuma análise usa, fica vazio.

Uso: python tratamento/restaurar_reduzido.py fb_reduzido.zip [dados/bruto]
"""
import csv
import io
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def main():
    z = zipfile.ZipFile(sys.argv[1])
    destino = Path(sys.argv[2]) if len(sys.argv) > 2 else BASE / "dados" / "bruto"
    destino.mkdir(parents=True, exist_ok=True)
    pontos = list(csv.DictReader(io.TextIOWrapper(z.open("pontos.csv"), encoding="utf-8")))
    por_dia, n = defaultdict(list), 0
    for r in csv.DictReader(io.TextIOWrapper(z.open("status_por_ciclo.csv"), encoding="utf-8")):
        for p, b in zip(pontos, r["bits"]):
            if b != "-":
                por_dia[r["data_hora"][:10]].append((r["data_hora"], r["ciclo_id"], p["chave"], p["tipo"], p["olt"],
                                                     "online" if b == "1" else "sem_resposta", ""))
                n += 1
    for dia, linhas in por_dia.items():
        with open(destino / f"varredura_{dia}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["data_hora", "ciclo_id", "chave", "tipo", "olt", "status", "rtt_ms"]); w.writerows(linhas)
    for nome in z.namelist():
        if nome.startswith("ciclos_") or nome == "coletor.log":
            (destino / nome).write_bytes(z.read(nome))
    print(f"{len(pontos)} pontos, {n} registros, {len(por_dia)} dias restaurados em {destino}")


if __name__ == "__main__":
    main()
