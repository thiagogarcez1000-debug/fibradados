# Registro da Sprint 03 (26/10 a 08/11/2026)

## Situação dos cards (15/11/2026)
| Card | Atividade | Situação | Evidência |
|---|---|---|---|
| C04 | Coletor de varreduras | Concluído: 24 h sem falhas atendidas (72,8 h verificadas, 28/10 10:07 a 31/10 10:52); ativo no servidor em 15/11 | `analise/verificar_coleta.py`, log do servidor |
| C05 | Ingestão das planilhas e do mapa | KMZ extraído em 15/11; em validação | `tratamento/extrair_kmz.py` |
| C08 | Eventos de queda e retorno | Implementado em 15/11; em validação (CS03b pendente) | `analise/eventos.py`, `testes/test_eventos.py` |
| C09 | Indicadores | Calculados em 15/11 com 72,8 h; em validação | `analise/eventos.py` |
| C10 | Quedas em massa | Regra testada (CS04a e CS04b) em 15/11; 1 grupo real a confirmar | `analise/eventos.py`, `testes/test_eventos.py` |

No período da Sprint 3 só foi feita a recuperação da Sprint 2 (28 e 31/10). C08 a C10 e o KMZ foram feitos em 15/11/2026, no período da Sprint 4.

## Situação da coleta (correção de 15/11/2026)
1. Implementação do coletor: 28/10/2026 (commits das 09:05).
2. Testes simulados: 28/10/2026, 3 de 3 aprovados.
3. Implantação e início do histórico: servidor Linux da TI, primeiro ciclo em 28/10/2026 10:03:07 (primeira linha do `coletor.log` do servidor). O computador da TI não gerou histórico.
4. Histórico verificado pelos arquivos: 28/10 10:07 a 31/10 10:52 (72,8 h, 874 de 874 ciclos).
5. Continuidade: em 15/11 22:04 havia um único processo ativo; o servidor reiniciou em 06/11 e o coletor voltou às 13:34. O log tem 6.207 ciclos registrados até 15/11 (inclui a série duplicada até 31/10). A cobertura (CS01) do período completo será medida com os arquivos copiados do servidor.

## Resultados (cópia de 28/10 10:07 a 31/10 10:52; preliminares)
| Indicador | Valor |
|---|---|
| Pontos ativos / sem resposta persistente | 259 / 321 |
| Quedas confirmadas (completas) | 154 (140) |
| Disponibilidade média dos ativos | 97,0% |
| MTTR / mediana | 65,9 min / 20 min |
| Concentração | 2 câmeras = 99 das 154 quedas |
| Grupo real | 29/10 13:02, 10 pontos em 4 portas da OLT 03 (hipótese a confirmar) |

## Validação
| Critério | Procedimento | Esperado | Encontrado | Decisão |
|---|---|---|---|---|
| CS03a | 6 séries sintéticas | eventos exatos, ±5 min, ±0,5 p.p. | 6 de 6 | Atendido |
| CS04a | 66 ONUs reais de 06/10 | só portas 7 e 8 da OLT 02 | 66 nas portas 7 e 8 | Atendido |
| CS04b | simulação do incidente | 2 grupos certos | conforme | Regra verificada (não comprova o incidente real) |
| CS02 | mesmos critérios no original e no integrado | integrado > original | 77,1% x 0% conferidos | Atendido, com ressalva (preenchimento igual) |
| CS03b / CS05 | conferência com a equipe | — | não realizada | Pendente (Sprint 4) |

Validação técnica feita pelo Gerente de TI (Thiago J. S. Garcez). A validação institucional com a equipe da sala da TI ainda não foi realizada.
