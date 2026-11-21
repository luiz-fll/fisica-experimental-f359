# Estado atual do projeto

> Estado verificado em 2026-11-21, após o relatório final (rascunho). Atualizar após cada execução que alterar o repositório.

## Situação

Pipeline completo e registrado. Hipóteses H1 e H2 e o modelo são os do relatório parcial, sem alteração (`PROJECT.md`, seção 1A). O relatório final mantém essas hipóteses e explica, na discussão, por que não se confirmaram.

Verificado nesta etapa: `python -m final.analisar` sobre `final/dados/` sai com código 0 (9 filmagens processadas, 0 falhas); `python -m final.tabelas_tex` exporta 9 tabelas do relatório; 217 testes passam.

## Resultados (saídas oficiais em `final/resultados/`)

- H2 (ordem completa): observada em 19/10 e 09/11; não em 26/10. Observada em 2 de 3 dias.
- H1 (ordem pelo produto $L\cdot r$): não observada em nenhum dia para os três líquidos.
- H1 para o par água--isopropanol: razão observada/prevista por $L\cdot r$ entre 0,91 e 1,18, nos três dias; prevista só pela taxa entre 4,1 e 4,6.
- Discussão (análises registradas no código):
  - Inclinação de $\log\tau \times \log(L\cdot r)$, com efeitos fixos de filmagem: $-0{,}89$ [$-1{,}16$; $-0{,}62$] (n = 27 janelas); álcool 70%: $-0{,}92$; álcool 99%: $-1{,}13$; água: não estimável; entre filmagens: $-0{,}24$ [$-0{,}73$; $0{,}25$].
  - Constância de $K = \tau\,(L\cdot r)$: CV médio dentro das filmagens $0{,}12$; entre filmagens $0{,}27$.
  - Precisão relativa da taxa por janela: água de 5% a 52% (mediana 46%); álcool 99%, de 3% a 27%.

## Código e registro

- `final/constantes.py`: NIST/JANAF; L da mistura por composição do vapor.
- `final/pipeline.py`: taxa com IC, L, L·r com IC, período com IC, gráficos e tabelas por filmagem.
- `final/comparacao.py`: comparação por dia e entre dias; razão água/álcool 99%; análise intra-filmagem (efeitos fixos, razões, constância de K, precisão). Tudo gravado em `comparacao/`.
- `final/tabelas_tex.py` (novo): exporta as tabelas LaTeX do relatório a partir dos resultados; sem recálculo.
- `final/metadados_filmagens.csv` (novo): horário de início e estado da caixa de cada filmagem; teste confere com os `.trk`.
- `tests/`: 217 testes, incluindo `test_relatorio_registro.py`, que confere os cálculos usados no relatório e a consistência de colunas das tabelas.

## Dados e limites

- `final/dados/`, `final/dados_old/`, `final/dados_exemplo/`, `parcial/`: não modificados.
- Caixa da balança aberta em todas as filmagens analisadas. A filmagem piloto (caixa fechada) não entra nos resultados.
- Limitações: um pássaro por líquido por dia; tempo como fator comum dentro da filmagem; L a 25 °C; extrapolação de Antoine para o isopropanol; anotação manual dos mergulhos sem concordância medida.

## Próximos passos

1. Segundo anotador e concordância dos mergulhos.
2. Mais pássaros por líquido, ou troca de pássaros entre líquidos, para estimar $K$ por pássaro.
3. Janelas mais longas ou mais dias, para resolver a taxa da água por janela.

## Última atualização

2026-11-21. Relatório final (rascunho) e registro das análises de discussão no código.
