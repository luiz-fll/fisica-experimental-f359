# Especificação do software de análise (versão enxuta)

## 1. Objetivo

Processar cada filmagem do passarinho bebedor, estimar período, taxa de evaporação (pela curva de massa), calor latente, produto L·r e energia por ciclo K, com incertezas, e gerar tabelas e figuras do relatório. O software não decide se a hipótese física é verdadeira.

## 2. Modelo e hipóteses (relatório parcial, mantidos)

- Modelo: $C\,\Delta T = -L\,\Delta m$; $K \equiv C|\Delta T|$; $\tau = K/(L\,|dm/dt|)$. H1: $\tau \propto 1/(L\,|dm/dt|)$, supondo $K$ constante entre os líquidos comparados.
- Estimativa do parcial: $|dm/dt| \propto M\,P_v$, índice $M\,P_v\,L \propto 1/\tau$. H2: $\tau(\text{isopropanol}) < \tau(\text{etanol }70\%) < \tau(\text{água})$.
- Mistura etanol 70 %: $x_{\text{etanol}} = 0{,}48$; índice $\sum x_i M_i P_i L_i \approx 2{,}3\times10^{5}$; calor latente de referência 920 kJ/kg (valor do parcial para o etanol); incerteza não estimada.

## 3. Dados

- `final/dados/`: nove filmagens, uma pasta por filmagem: `tracker.csv`, `massa.csv`, `mergulhadas.csv`, `condicoes.csv`, e o `.trk`. Somente leitura.
- `final/metadados_filmagens.csv`: dia e caixa da balança. Horários de arquivo de vídeo não são usados: são de envio, não de início.
- Validação: `final/analisar.py` (erros bloqueiam a filmagem; avisos não). Uma filmagem inválida não interrompe o lote.

## 4. Métodos

- **Períodos:** diferenças entre mergulhos consecutivos; média, desvio, erro padrão e IC95% (t, n − 1 g.l.).
- **Curva de massa:** parábola $m(t) = c_0 + c_1 t + c_2 t^2$ por mínimos quadrados; $u = \sqrt{\sum r^2/(N-3)}$; $\operatorname{cov} = u^2 (X^T X)^{-1}$. Taxa média (secante) e instantânea com incerteza pelo gradiente.
- **Comparações:** reta (mesma taxa média quando os tempos são igualmente espaçados; incerteza diferente; resíduos com padrão sistemático nos álcoois). Cúbico só como estimativa do erro sistemático da escolha do modelo: taxa média entre −2,2 % e +6,2 % diferente da parábola (linha do orçamento).
- **Análise por ciclo:** para cada ciclo, taxa instantânea no ponto médio, $L\,r$ e $K_i$; inclinação de $\log\tau$ contra $\log(L\,r)$ no ensaio, com IC95% e variação de $L\,r$. Sem limiar de interpretação: a leitura é feita no texto. IC otimista: ciclos não são independentes.
- **Mistura:** $L = w\,L_{\text{etanol}} + (1-w)\,L_{\text{água}}$ com $w = 0{,}70$ em massa (composição do **líquido**, mesma premissa da heurística do parcial): 1375 kJ/kg, incerteza de 0,4 % dos calores latentes puros. Sensibilidade: composição do vapor no início (1142 kJ/kg). Preparação não medida: −1,1 % por 1 % de etanol.
- **K e L·r por ensaio:** taxa média e período médio; propagação em primeira ordem.

## 5. Saídas

`python -m final.analisar --diretorio final/dados --saida final/resultados --relatorio relatorio`:
- `final/resultados/tabelas/*.csv` e `tabelas_tex/t_*.tex`: `parcial`, `condicoes`, `filmagens`, `taxa_curva`, `hipoteses`, `hipoteses_ordem`, `K`, `inclinacao_ciclos`, `orcamento`; e `tendencia.csv`.
- `final/resultados/figuras/`: `mergulhos_alcool99_dia1`, `massa_unida`, `periodo_unida`, `taxa_curva_unida`, `relacao_unida`, `ciclos_unida`.
- `--relatorio` copia as tabelas `.tex` e as figuras para `relatorio/`.

## 6. Testes

`python -m pytest`: validação e CLI (`test_analisar.py`), cálculos com resultado conhecido (`test_calculos.py`), constantes do parcial (`test_constantes.py`), tabelas (`test_tabelas.py`), e referência independente sobre os dados reais (`test_referencia.py`).
