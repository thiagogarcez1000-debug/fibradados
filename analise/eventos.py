"""Reconstrução dos eventos de queda (C08), indicadores (C09) e quedas em massa (C10).

Uso: python analise/eventos.py [--intervalo 300] [--serie N]
Entrada: dados/bruto/ (varreduras e ciclos) e dados/tratado/cadastro_pontos.csv
Saída (dados/tratado/, fora do Git):
    eventos.csv              um evento por linha (uso interno: tem a chave do ponto)
    indicadores_ponto.csv    disponibilidade, quedas e MTTR por ponto (uso interno)
    indicadores_agregados.csv  por tipo, OLT e porta (números agregados, sem IPs)
    grupos_massa.csv         grupos de quedas simultâneas na mesma porta GPON/CTO
    quedas_por_hora.csv      início das quedas por hora do dia (PA03, exploratória)

Regras: docs/regras_eventos.md (estados, ciclo inválido, lacunas, eventos incompletos,
quedas em massa como hipótese).
"""
import argparse
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
TRAT = BASE / "dados" / "tratado"


def reconstruir(horarios, online, intervalo=300, lacuna_max_min=30):
    """Recebe os horários dos ciclos válidos (ordenados) e se o ponto respondeu em cada um.
    Devolve (eventos, ciclos_online, ciclos_observados). Regras da seção 3 e 4 de regras_eventos.md."""
    horarios = list(pd.to_datetime(horarios)); online = list(online)
    eventos, i, n = [], 0, len(horarios)
    while i < n:
        if online[i]:
            i += 1; continue
        j = i
        while j + 1 < n and not online[j + 1]:
            j += 1
        if j - i + 1 >= 2:                                   # queda confirmada: 2+ ciclos seguidos
            ini, marca = horarios[i], []
            if i == 0:
                marca.append("inicio_nao_observado")
            fim = horarios[j + 1] if j + 1 < n else None
            if fim is None:
                marca.append("aberto")
            # lacunas de coleta dentro do evento
            lac = sum(max(0, (horarios[k + 1] - horarios[k]).total_seconds() - intervalo)
                      for k in range(i, min(j + 1, n - 1)))
            maior = max([(horarios[k + 1] - horarios[k]).total_seconds() for k in range(i, min(j + 1, n - 1))] or [0])
            if maior >= lacuna_max_min * 60:
                marca.append("fim_nao_observado")
            elif lac > 0:
                marca.append("com_lacuna")
            dur = ((fim or horarios[j] + pd.Timedelta(seconds=intervalo)) - ini).total_seconds() - lac
            eventos.append({"inicio": ini, "fim": fim, "duracao_min": round(dur / 60, 1),
                            "ciclos": j - i + 1, "marca": ";".join(marca),
                            "completo": not marca or marca == ["com_lacuna"]})
        i = j + 1
    return eventos, sum(online), n


def agrupar_massa(ev, janela_min=10, minimo=3, nivel="porta"):
    """Quedas que começam numa janela de 10 min e têm a mesma OLT e porta GPON formam um grupo (hipótese).
    nivel="olt": mesma OLT, qualquer porta (grupo que atinge várias portas aponta para a OLT ou o backbone)."""
    por = ["olt", "porta_gpon"] if nivel == "porta" else ["olt"]
    ev = ev.dropna(subset=por).sort_values("inicio")
    grupos = []
    for k, g in ev.groupby(por):
        olt, porta = (k if nivel == "porta" else (k[0] if isinstance(k, tuple) else k, None))
        ini, atual = None, []
        for _, e in g.iterrows():
            if ini is not None and (e["inicio"] - ini).total_seconds() <= janela_min * 60:
                atual.append(e)
            else:
                if len(atual) >= minimo:
                    grupos.append((olt, porta, atual))
                ini, atual = e["inicio"], [e]
        if len(atual) >= minimo:
            grupos.append((olt, porta, atual))
    return [{"nivel": nivel, "olt": o, "porta_gpon": int(p) if p is not None else "",
             "portas": len({x["porta_gpon"] for x in a}), "inicio": a[0]["inicio"], "pontos": len(a),
             "classificacao": "possivel falha em trecho comum (hipotese)" if nivel == "porta"
             else "possivel falha na OLT ou acima dela (hipotese)"} for o, p, a in grupos]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--intervalo", type=int, default=300)
    ap.add_argument("--serie", type=int, default=0, help="força a série pela fase (ex.: 2 na cópia de 28 a 31/10)")
    a = ap.parse_args()
    bruto = BASE / "dados" / "bruto"
    c = pd.concat([pd.read_csv(f) for f in sorted(bruto.glob("ciclos_*.csv"))], ignore_index=True)
    c["inicio"] = pd.to_datetime(c["inicio"]); c = c.sort_values("inicio").reset_index(drop=True)
    import importlib.util, sys
    spec = importlib.util.spec_from_file_location("vc", BASE / "analise" / "verificar_coleta.py")
    vc = importlib.util.module_from_spec(spec); spec.loader.exec_module(vc)
    c["principal"] = (vc.separar_series(c, a.intervalo) == a.serie) if a.serie else vc.serie_principal(c, a.intervalo)
    validos = c[c.principal & (c.responderam > 0)]                     # ciclo inválido vira sem_coleta
    v = pd.concat([pd.read_csv(f, usecols=["data_hora", "ciclo_id", "chave", "status"])
                   for f in sorted(bruto.glob("varredura_*.csv"))], ignore_index=True)
    v = v[v.ciclo_id.isin(validos.ciclo_id)]
    v["data_hora"] = pd.to_datetime(v["data_hora"]); v["on"] = v.status.eq("online")
    cad = pd.read_csv(TRAT / "cadastro_pontos.csv")

    linhas, eventos = [], []
    for chave, g in v.sort_values("data_hora").groupby("chave"):
        ev, on, obs = reconstruir(g["data_hora"], g["on"], a.intervalo)
        persist = on == 0
        for e in ev:
            e["chave"] = chave
        if not persist:
            eventos += ev
        compl = [e for e in ev if e["completo"]]
        linhas.append({"chave": chave, "ciclos_observados": obs, "ciclos_online": on,
                       "disponibilidade_pct": round(100 * on / obs, 2) if obs else None,
                       "sem_resposta_persistente": persist,
                       "quedas": 0 if persist else len(ev),
                       "quedas_completas": 0 if persist else len(compl),
                       "mttr_min": round(sum(e["duracao_min"] for e in compl) / len(compl), 1) if compl and not persist else None,
                       "falhas_isoladas": int(((~g["on"]) & g["on"].shift(1, fill_value=True) & g["on"].shift(-1, fill_value=True)).sum())})
    ind = pd.DataFrame(linhas).merge(cad[["chave", "tipo", "olt", "porta_gpon", "cto", "situacao_cadastro", "apto_indicador_olt"]],
                                     on="chave", how="left")
    ev = pd.DataFrame(eventos)
    if len(ev):
        ev = ev.merge(cad[["chave", "tipo", "olt", "porta_gpon", "cto"]], on="chave", how="left")
    TRAT.mkdir(parents=True, exist_ok=True)
    ev.to_csv(TRAT / "eventos.csv", index=False); ind.to_csv(TRAT / "indicadores_ponto.csv", index=False)

    ativos = ind[~ind.sem_resposta_persistente]
    def agg(df, por):
        r = df.groupby(por).agg(pontos=("chave", "size"), disponibilidade_media_pct=("disponibilidade_pct", "mean"),
                                quedas=("quedas", "sum"), pontos_com_queda=("quedas", lambda s: int((s > 0).sum())))
        return r.round(2).reset_index()
    out = []
    for por in ("tipo", "olt"):
        x = agg(ativos if por == "tipo" else ativos[ativos.apto_indicador_olt == True], por)
        x.insert(0, "dimensao", por); x = x.rename(columns={por: "valor"}); out.append(x)
    pd.concat(out).to_csv(TRAT / "indicadores_agregados.csv", index=False)
    # Sprint 04: quedas com início não observado (já estavam fora no 1º ciclo) não formam grupo
    evg = ev[~ev.marca.fillna("").str.contains("inicio_nao")] if len(ev) else ev
    grupos = pd.DataFrame(agrupar_massa(evg) + [g for g in agrupar_massa(evg, nivel="olt") if g["portas"] > 1]) if len(evg) else pd.DataFrame()
    if len(grupos):
        # alerta: grupo que começa até 30 min depois de um ciclo inválido (falha do lado do coletor) pode ser efeito dela
        inval = c[c.principal & (c.responderam == 0)]["inicio"]
        grupos["perto_de_ciclo_invalido"] = grupos["inicio"].apply(
            lambda t: bool(((t - inval) >= pd.Timedelta(0)).any() and ((t - inval)[(t - inval) >= pd.Timedelta(0)].min() <= pd.Timedelta(minutes=30))))
    grupos.to_csv(TRAT / "grupos_massa.csv", index=False)
    if len(ev):
        ev.groupby(ev["inicio"].dt.hour).size().rename("quedas").to_csv(TRAT / "quedas_por_hora.csv")

    compl = ev[ev.completo] if len(ev) else ev
    print(f"periodo: {validos.inicio.min():%d/%m %H:%M} a {validos.inicio.max():%d/%m %H:%M} "
          f"({len(validos)} ciclos validos da serie principal)")
    print(f"pontos: {len(ind)} | ativos: {len(ativos)} | sem resposta persistente: {int(ind.sem_resposta_persistente.sum())}")
    print(f"quedas confirmadas: {len(ev)} | completas: {len(compl)} | abertas: {int(ev.marca.str.contains('aberto').sum()) if len(ev) else 0}"
          f" | inicio nao observado: {int(ev.marca.str.contains('inicio_nao').sum()) if len(ev) else 0}")
    print(f"pontos ativos com queda: {int((ativos.quedas > 0).sum())} | falhas isoladas (1 ciclo): {int(ativos.falhas_isoladas.sum())}")
    if len(compl):
        print(f"MTTR geral: {compl.duracao_min.mean():.1f} min | mediana: {compl.duracao_min.median():.1f} min | max: {compl.duracao_min.max():.1f} min")
    print(f"disponibilidade media dos ativos: {ativos.disponibilidade_pct.mean():.2f}%")
    print(pd.concat(out).to_string(index=False))
    print(f"grupos de quedas simultaneas (10 min, 3+ pontos; por porta e por OLT com 2+ portas): {len(grupos)}")
    if len(grupos):
        print(grupos.to_string(index=False))


if __name__ == "__main__":
    main()
