"""Kit de validação com a equipe de TI (cards C12 e CS03b) – gera a planilha que a equipe preenche.

Uso: python analise/kit_validacao.py [--semente 2026]
Saída: dados/tratado/validacao_equipe.xlsx (fora do Git: tem nomes de unidades)

Abas:
  Roteiro          – passo a passo e regras de preenchimento
  Quedas_amostra   – 10 quedas completas sorteadas (semente fixa, reprodutível) para conferência (CS03b)
  Quedas_simultaneas – grupos de quedas em até 10 min e os pontos de cada um (hipóteses a confirmar)
  Pendencias_cadastro – pendências encontradas no cadastro, para encaminhamento
  Sem_resposta     – pontos que não responderam em nenhum ciclo, para a equipe dizer a situação real
  Avaliacao_painel – avaliação do painel (C11) por quem vai usá-lo
Nada é preenchido pelo script: as colunas de resposta saem vazias.
"""
import argparse
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
TRAT = BASE / "dados" / "tratado"

ROTEIRO = [
    "Objetivo: conferir com a equipe se os resultados do FibraDados batem com o que aconteceu na rede.",
    "Participantes: técnicos da Gerência de TI que acompanham a rede (registrar só o cargo/função, não o nome).",
    "1. Quedas_amostra: para cada queda, consultar o painel NOC, o Zabbix, chamados ou o histórico da equipe e responder se a queda aconteceu e se o horário confere (tolerância de 10 min).",
    "2. Quedas_simultaneas: dizer se houve falha comum (cabo, caixa, OLT, energia) no horário indicado. A classificação do sistema é hipótese.",
    "3. Pendencias_cadastro: indicar o encaminhamento (corrigir, manter, verificar em campo).",
    "4. Sem_resposta: indicar a situação real do ponto (desativado, bloqueia ping, fora do ar, IP errado, não sabe).",
    "5. Avaliacao_painel: abrir painel_disponibilidade.html e responder às perguntas (nota de 1 a 5 e sugestões).",
    "Critério CS03b: pelo menos 8 das 10 quedas confirmadas com horário dentro da tolerância.",
    "Quem desenvolveu o projeto (Gerente de TI) não preenche as respostas: apenas conduz a conferência.",
]
PERGUNTAS = [
    "Fica claro qual período os números cobrem?",
    "Fica claro quantos pontos entram nos indicadores e quantos ficaram de fora?",
    "A disponibilidade por OLT e as quedas por hora ajudam a decidir onde agir?",
    "A lista de quedas de um ponto ajuda a cobrar a empresa de manutenção?",
    "Você usaria o painel na rotina da equipe?",
]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--semente", type=int, default=2026); a = ap.parse_args()
    cad = pd.read_csv(TRAT / "cadastro_pontos.csv")
    ev = pd.read_csv(TRAT / "eventos.csv", parse_dates=["inicio", "fim"]).merge(cad[["chave", "nome"]], on="chave", how="left")
    ind = pd.read_csv(TRAT / "indicadores_ponto.csv").merge(cad[["chave", "nome"]], on="chave", how="left")
    gm = pd.read_csv(TRAT / "grupos_massa.csv", parse_dates=["inicio"])

    comp = ev[ev.completo == True]  # noqa: E712
    # no máximo 2 quedas por ponto, para a amostra não ficar concentrada nas câmeras com muitas quedas
    base = comp.groupby("chave", group_keys=False).apply(lambda g: g.sample(min(len(g), 2), random_state=a.semente))
    amostra = base.sample(min(10, len(base)), random_state=a.semente).sort_values("inicio")
    q = pd.DataFrame({
        "nº": range(1, len(amostra) + 1), "ponto": amostra.nome.values, "tipo": amostra.tipo.values,
        "OLT": amostra.olt.values, "porta": amostra.porta_gpon.values, "CTO": amostra.cto.values,
        "início (sistema)": amostra.inicio.dt.strftime("%d/%m/%Y %H:%M").values,
        "retorno (sistema)": amostra.fim.dt.strftime("%d/%m/%Y %H:%M").values,
        "duração (min)": amostra.duracao_min.values,
        "A queda aconteceu? (Sim/Não/Sem registro)": "", "Horário confere ±10 min? (Sim/Não)": "",
        "Fonte consultada": "", "Causa conhecida": "", "Conferido por (cargo)": "", "Data": ""})

    linhas = []
    for g in gm.itertuples():
        mesmo = ev[(ev.olt == g.olt) & ((ev.inicio - g.inicio).abs() <= pd.Timedelta(minutes=10))]
        if pd.notna(g.porta_gpon):
            mesmo = mesmo[mesmo.porta_gpon == g.porta_gpon]
        for e in mesmo.itertuples():
            linhas.append({"grupo": f"{g.olt} · {'porta ' + str(int(g.porta_gpon)) if pd.notna(g.porta_gpon) else 'várias portas'} · {g.inicio:%d/%m %H:%M}",
                           "classificação do sistema (hipótese)": g.classificacao, "ponto": e.nome, "porta": e.porta_gpon,
                           "CTO": e.cto, "início": f"{e.inicio:%d/%m %H:%M}", "retorno": "" if pd.isna(e.fim) else f"{e.fim:%d/%m %H:%M}",
                           "Houve falha comum? (Sim/Não/Não sabe)": "", "Causa": "", "Conferido por (cargo)": ""})
    simult = pd.DataFrame(linhas)

    pend = pd.read_excel(TRAT / "pendencias_cadastro.xlsx", sheet_name="Detalhe").drop(columns=["chave"], errors="ignore")
    pend["Encaminhamento (corrigir/manter/verificar em campo)"] = ""; pend["Responsável (cargo)"] = ""
    sem = ind[ind.sem_resposta_persistente == True][["nome", "tipo", "olt", "porta_gpon", "cto"]].sort_values(["tipo", "olt", "nome"])  # noqa: E712
    sem["Situação real (desativado/bloqueia ping/fora do ar/IP errado/não sabe)"] = ""
    aval = pd.DataFrame({"pergunta": PERGUNTAS, "nota 1 a 5 – avaliador 1": "", "nota 1 a 5 – avaliador 2": "", "comentário": ""})
    aval.loc[len(aval)] = ["Sugestões de mudança no painel", "", "", ""]

    saida = TRAT / "validacao_equipe.xlsx"
    with pd.ExcelWriter(saida, engine="openpyxl") as w:
        pd.DataFrame({"Roteiro da conferência": ROTEIRO}).to_excel(w, "Roteiro", index=False)
        q.to_excel(w, "Quedas_amostra", index=False)
        simult.to_excel(w, "Quedas_simultaneas", index=False)
        pend.to_excel(w, "Pendencias_cadastro", index=False)
        sem.to_excel(w, "Sem_resposta", index=False)
        aval.to_excel(w, "Avaliacao_painel", index=False)
        for ws in w.book.worksheets:
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = min(48, max(10, max(len(str(c.value or "")) for c in col) + 2))
            ws.freeze_panes = "A2"
    print(f"kit: {saida} | amostra {len(q)} quedas | {simult.grupo.nunique() if len(simult) else 0} grupos ({len(simult)} linhas) | "
          f"{len(pend)} pendências | {len(sem)} sem resposta")


if __name__ == "__main__":
    main()
