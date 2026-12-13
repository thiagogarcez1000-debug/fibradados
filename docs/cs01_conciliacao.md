# Conciliação do CS01 – cobertura da coleta (revisão de 13/12/2026)

Saída sanitizada de `analise/verificar_coleta.py` sobre o histórico de 28/10/2026 10:03 a 01/12/2026 09:01 (intervalo nominal de 5 min). Só contagens de ciclos: sem IPs, sem status por ponto.

## Regra de contagem
1. **Registrados**: todos os ciclos gravados nos arquivos `ciclos_*.csv` (10.657).
2. **Série principal**: um ciclo a cada 5 min. Quando dois processos gravam ao mesmo tempo, as séries são separadas pela fase do horário; fica a que continua depois do trecho. Ciclo que cai a menos de 2,5 min do anterior aceito é **duplicado** (9.778 na série principal; 879 duplicados).
3. **Ausentes**: em cada intervalo maior que 7,5 min entre ciclos da série principal, ausentes = arredondamento(intervalo ÷ 5 min) − 1 (3 ausentes, um em cada reinício do coletor).
4. **Esperados** = série principal + ausentes = 9.778 + 3 = **9.781**.
5. **Inválidos**: ciclos da série principal em que nenhum ponto respondeu, tratados como sem coleta (8).
6. **Válidos** = série principal − inválidos = **9.770**.
7. **CS01** = válidos ÷ esperados = 9.770 ÷ 9.781 = **99,89%** (meta: 95%).

## Por que o valor anterior era 9.779
A versão 5.0 usou período ÷ 5 min + 1 = 9.779, que supõe uma única fase do início ao fim. Em cada reinício o processo novo começa em outra fase, e a grade de horários se desloca. Contando os ausentes pelos intervalos reais, a série principal tem 9.781 posições. Em 06/11, por exemplo, há 288 ciclos gravados e 289 posições.

## Duplicados (879)
- 876 do segundo coletor que rodou junto de 28/10 a 31/10/2026 (encerrado em 31/10 às 10:58);
- 3 nos reinícios de 06/11, 17/11 e 30/11 (um em cada).
A versão 5.0 informou 878 + 1; a contagem correta, por dia, está abaixo.

## Por dia
| dia | registrados | série principal | duplicados | ausentes | inválidos | esperados | válidos |
|---|---|---|---|---|---|---|---|
| 2026-10-28 | 335 | 167 | 168 | 0 | 1 | 167 | 166 |
| 2026-10-29 | 576 | 288 | 288 | 0 | 0 | 288 | 288 |
| 2026-10-30 | 576 | 288 | 288 | 0 | 0 | 288 | 288 |
| 2026-10-31 | 420 | 288 | 132 | 0 | 0 | 288 | 288 |
| 2026-11-01 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-02 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-03 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-04 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-05 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-06 | 289 | 288 | 1 | 1 | 0 | 289 | 288 |
| 2026-11-07 | 288 | 288 | 0 | 0 | 3 | 288 | 285 |
| 2026-11-08 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-09 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-10 | 288 | 288 | 0 | 0 | 3 | 288 | 285 |
| 2026-11-11 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-12 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-13 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-14 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-15 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-16 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-17 | 288 | 287 | 1 | 1 | 0 | 288 | 287 |
| 2026-11-18 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-19 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-20 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-21 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-22 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-23 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-24 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-25 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-26 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-27 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-28 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-29 | 288 | 288 | 0 | 0 | 0 | 288 | 288 |
| 2026-11-30 | 288 | 287 | 1 | 1 | 1 | 288 | 286 |
| 2026-12-01 | 109 | 109 | 0 | 0 | 0 | 109 | 109 |
| TOTAL | 10657 | 9778 | 879 | 3 | 8 | 9781 | 9770 |
