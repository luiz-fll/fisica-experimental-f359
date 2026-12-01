# Log do projeto (append-only)

## 2026-11-22 — Repositório enxuto (versão atual)

Repositório recriado para o relatório no modelo do professor, com o modelo e a heurística do relatório parcial.

### Decisões do pesquisador
- Parábola como método principal de taxa (plano prevê "curva de variação de massa"); reta e cúbico como comparação.
- Estimativa da mistura exatamente como no parcial: x_etanol = 0,48; índice da soma; calor latente de referência 920 kJ/kg; incerteza não estimada.
- Etanol puro incluído na tabela de referência do parcial.
- Horários de arquivo de vídeo não são usados (são de envio ao WhatsApp).
- Análise pela curva por ciclo, com limiar de interpretação declarado (L·r varia ≥ 35 % no ensaio).

### Alterações
- Novo repositório: `final/` reescrito (massa, curva, periodos, incertezas, constantes, pipeline, figuras, tabelas, analisar); validação dos dados mantida.
- Removidos: análises por janela, comparação intra-filmagem, comparação entre dias, cálculos de massa por ciclo, testes de homogeneidade, autocorrelação e K por janela.
- Testes: 76 passam, incluindo referência independente sobre os dados reais.

### Achados
- Reta e parábola dão a mesma taxa média (tempos igualmente espaçados); a parábola muda a taxa instantânea e a incerteza.
- Cúbico altera a taxa média em −2,2 % a +6,2 %: incluído no orçamento como erro sistemático de modelo.
- Com 920 kJ/kg, H1 coincide em 19/10; com 1142 kJ/kg, não. A concordância de H1 em um dia depende do valor da mistura.
- Inclinação por ciclo com a curva: IC95% contém −1 em todos os seis ensaios de álcool; água 19/10 dá −0,45.

### Erros encontrados e corrigidos na construção
- Tabela de hipóteses em LaTeX não trazia as colunas de concordância (corrigido com tabela de ordem).
- Critério de interpretação da inclinação deixava água com inclinações sem sentido (corrigido com limiar logarítmico declarado).
- Rótulos de eixo log em notação científica (corrigido).

## 2026-11-22 — Decisões sobre incerteza, limiar e comparações

### Decisões
- Calor latente da mistura: 920 kJ/kg (referência do parcial) para os cálculos. Faixa 1142–1375 kJ/kg (início do ensaio) como incerteza sistemática, não limitada ao ensaio. Não estimar L pelo resultado (circular: H1 usa L).
- Limiar de 35 % para interpretar inclinações: removido. Leitura feita com variação de L·r e IC.
- Cúbico: fora da tabela do relatório; uma linha do orçamento (−2,2 % a +6,2 % na taxa média).
- Teoria cinética: uma frase na discussão, como fragilidade da heurística de H2 (P_v√M vs M·P_v).
- Janelas: dispensadas; a análise por ciclo com a curva as substitui.
- Gráfico de período por tempo: restaurado.
- Tabela por líquido: incertezas do período e do L·r.

### Alterações
- `final/figuras.py`: `periodo_unida`. `final/tabelas.py`: tabela por líquido com incertezas; `tabela_inclinacao_ciclos` sem limiar; `tendencia.csv`; `modelos` removida das saídas (cálculo mantido para o orçamento).
- Relatório reescrito (10 páginas, corpo de 1.9 mil palavras).
- Testes: 76 passam.

### Verificações
- Sensibilidade de H1 em 19/10: com L_mistura = 920, L·r etanol 0,433 W < isopropanol 0,443 W (concorda); com 1142, 0,538 W; com 1375, 0,648 W (não concorda).
- Razão terço final/inicial do período: água 1,20–1,61; álcoois 1,76–2,38 (tendencia.csv).

## 2026-11-22 — Ponderação da mistura pelo líquido (decisão final)

### Decisões
- H2 preservada: o índice do parcial (x_etanol = 0,48, composição do líquido) não muda.
- L da mistura ponderado pela composição do líquido (70 % em massa): 1375 kJ/kg, para manter a coerência com a heurística. Premissa explícita; a sensibilidade ao vapor inicial (1142) é apresentada.
- Incerteza do L da mistura: 0,4 % (propagada dos puros). Preparação: não medida, sensibilidade −1,1 % por 1 % de massa.
- Cúbico: descreve o erro de extração da taxa (forma da curva), não o erro do modelo físico. O erro do modelo físico aparece na variação de K.

### Resultados
- H1 não coincide em nenhum dia, nem com L do vapor (1142). H2 coincide em 19/10 e 09/11.
- K da mistura: 11,0 / 12,3 / 15,0 J (run-level).

### Correções de código e teste
- `final/constantes.py`: referência de 920 removida; `l_mistura_liquido_kj_kg`, `incerteza_rel_l_mistura_liquido`, `l_mistura_vapor_inicio_kj_kg`.
- `final/tabelas.py`: orçamento com a mistura (ponderação, preparação, vapor); hipóteses com coluna de sensibilidade (`H1_concorda_com_L_vapor`).
- Testes: 76 passam, referência independente da mistura pela ponderação.

## 2026-11-22 — Legenda de dias, resolução de H2 na tabela, referência de Gluck, texto do usuário

### Decisões
- `relatorio/main.tex` passa a ser a versão do usuário, com correções de fato (ver abaixo).
- H2: a incerteza não separa os pares vizinhos em 19/10 e 09/11, e em 26/10 a ordem contrariada tem separação de 1,2 σ. H2 não é testada de forma conclusiva; só isopropanol–água é separado nos três dias.
- Referência de Gluck (Physics Project Lab, Oxford University Press, 2015) citada na introdução como origem do arranjo. Detalhes bibliográficos a verificar.

### Alterações
- `final/figuras.py`: legenda de dias no gráfico de ciclos.
- `final/tabelas.py`: tabela de ordem marca H2 como "sim, não resolvido" quando algum par vizinho não é separado (critério: diferença > incerteza combinada, 1 σ).
- Relatório: frases de H2 nos Resultados, Discussão e Conclusões corrigidas; legenda da tabela de ordem; entrada [4].

## Revisão do relatório: incertezas e formatação (ChatGPT, pontos aceitos)

- Pipeline: `taxa_curva` com incertezas; `periodo` (n, s, u(τ)); `parabola_exemplo` (coeficientes, incertezas, correlação); `orcamento` com coluna "tratamento" (propagada, sistemática ou sensibilidade).
- Relatório: apêndice com MMQ da reta, covariância da parábola, taxa média e instantânea, período, calor latente da mistura explícito (0,44 %), propagação até K com exemplo numérico, método do IC da Tabela 6 e tratamento das fontes.
- Formatação: página A4 e margens gravadas no documento (antes faltavam); número de página no cabeçalho, à direita, como no modelo; fontes Times New Roman 11 pt (corpo) e Arial (títulos), conforme o PDF do modelo.
- Extensão: corpo 1–7 com 1.941 palavras; total de parágrafos com apêndice e legendas: 2.497.
