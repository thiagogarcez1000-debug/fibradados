# Manual de atualização do FibraDados (C12)

Como gerar de novo os indicadores, o painel e a planilha de validação com os dados mais recentes.
Os dados da rede **não** vão para o Git: ficam em `dados/` (bloqueado pelo `.gitignore`).

## 1. No servidor (onde o coletor roda)
O coletor grava em `/root/fibradados/dados/bruto/` a cada 5 minutos. Para conferir se está ativo:
```bash
pgrep -af coletor.py && tail -2 /root/fibradados/dados/bruto/coletor.log
```
Se não estiver rodando (por exemplo, depois de reiniciar o servidor):
```bash
cd /root/fibradados && TZ=America/Sao_Paulo nohup python3 ingestao/coletor.py --intervalo 300 > /dev/null 2>&1 &
```
Gerar o pacote compacto do histórico (menos de 1 MB por mês):
```bash
cd /root/fibradados && python3 ingestao/reduzir_historico.py dados/bruto /root/fb_reduzido.zip
```

## 2. No computador da análise
```powershell
scp root@IP_DO_SERVIDOR:/root/fb_reduzido.zip .
```
```bash
python tratamento/restaurar_reduzido.py fb_reduzido.zip   # refaz dados/bruto/
python analise/verificar_coleta.py                          # CS01: cobertura, lacunas, inválidos
python analise/eventos.py                                   # quedas, indicadores, grupos
python tratamento/conciliar_kmz.py                          # só quando o mapa mudar
python analise/painel.py                                    # dados/tratado/painel_disponibilidade.html
python analise/kit_validacao.py                             # dados/tratado/validacao_equipe.xlsx
python -m pytest -q testes                                  # conferir que as regras continuam válidas
```
O cadastro integrado (`dados/tratado/cadastro_pontos.csv`) só precisa ser refeito quando as planilhas mudarem:
`python ingestao/importar_fontes.py` e `python tratamento/cadastro_integrado.py`.

## 3. Como ler o painel
- O topo sempre mostra o **período**, a **cobertura** e quantos pontos ficaram **fora** dos indicadores.
- A disponibilidade vale só para os pontos considerados; os excluídos precisam de verificação da equipe.
- Grupos de quedas simultâneas são **hipóteses** de causa até a equipe confirmar.
