# Registro da Sprint 04 (09/11 a 22/11/2026)

Nada da Sprint 4 foi executado no período oficial. A execução foi em **01/12/2026**, dentro do prazo de envio (02/12).

## Histórico consolidado (CS01)
O histórico do servidor (28/10 10:03 a 01/12 09:01) foi copiado em **pacote compacto** gerado no próprio servidor
(`ingestao/reduzir_historico.py`, mesmo código do `reduzir.py` usado no servidor: status de cada ponto em cada ciclo + `ciclos_*.csv` + `coletor.log`) e restaurado com
`tratamento/restaurar_reduzido.py`. A restauração foi conferida contra os arquivos originais de 29/10: os 334.080
registros são iguais; só o tempo de resposta (`rtt_ms`), que nenhuma análise usa, fica vazio.

| Medida | Valor |
|---|---|
| Período da série principal | 28/10 10:07:19 a 01/12 09:01:13 (814,9 h) |
| Ciclos esperados / gravados | 9.779 / 9.778 |
| Ciclos ausentes | 3 (reinícios de 06/11 13:17→13:24, 17/11 08:54→09:02 e 30/11 13:22→13:31) |
| Ciclos duplicados (fora da série principal) | 879 (878 do 2º coletor de 28 a 31/10 e 1 em cada reinício) |
| Ciclos inválidos (nenhum ponto respondeu) | 8 (28/10 14:42; 07/11 13:49, 13:54, 13:59; 10/11 03:39, 04:09, 04:14; 30/11 15:31) |
| Ciclos válidos | 9.770 (cobertura válida 99,9%) |

Regra da série principal revisada em 01/12 (`analise/verificar_coleta.py`): trecho com dois coletores → fase que
continua; reinícios → ciclo a menos de meio intervalo do anterior é duplicado. Teste: `testes/test_sprint4.py`.

## Indicadores reprocessados (C08–C10)
| Indicador | 28–31/10 (v4.0) | 28/10–01/12 (v5.0) |
|---|---|---|
| Pontos considerados / excluídos | 259 / 321 | 282 (48,6%) / 298 (51,4%) |
| Quedas confirmadas / completas | 154 / 140 | 1.693 / 1.652 |
| Disponibilidade média dos considerados | 97,0% | 87,5% (mediana 99,7%) |
| MTTR / mediana | 65,9 / 20 min | 271,9 / 20 min |
| Grupos de quedas simultâneas | 3 | 44 (26 por porta, 18 por OLT) |

Conferência: refazendo de 28 a 31/10 só com os 259 pontos da v4.0, as 154 quedas se repetem.
Grupos com início não observado deixaram de contar; 6 grupos começam até 30 min após ciclo inválido e estão marcados.

## Conciliação do mapa (`tratamento/conciliar_kmz.py`)
| Recorte | Trechos | km |
|---|---|---|
| Extração da Sprint 3 (todas as linhas do KMZ) | 1.625 | 592,3 |
| Geometrias repetidas (mesmo traçado em duas pastas) | 573 | 152,6 |
| Rede sem repetição | 1.052 | 439,7 |
| Só PANA_001 – As Built | 1.155 | 384,1 |
A pasta CERTIFICAÇÃO repete 378 de 387 trechos da pasta CABOS. O valor de 396 km da proposta veio de planilha derivada
anterior ao projeto, cujo cálculo não foi localizado; nenhum recorte do KMZ dá exatamente 396 km. Fica registrado como
valor histórico, sem substituição automática.

## Painel (C11) e validação (C12)
`analise/painel.py` gera `painel_disponibilidade.html` (arquivo único, sem internet, sem IPs) e
`analise/kit_validacao.py` gera `validacao_equipe.xlsx` (10 quedas sorteadas, grupos, pendências, sem resposta e
avaliação do painel). A aplicação com a equipe da TI é registrada no relatório (versão 5.0).
