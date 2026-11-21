# Especificação do software de análise

## 1. Objetivo

Construir um pipeline reprodutível que processe cada filmagem do pássaro bebedor independentemente, estime períodos de mergulho e taxa de variação da massa, gere tabelas, gráficos e resumos e permita comparar resultados entre ensaios em etapa própria. O software produz estimativas e diagnósticos; não decide se a hipótese física é verdadeira.

## 1A. Modelo e hipóteses (relatório parcial, mantidos sem alteração)

O modelo e as hipóteses são os do relatório parcial. Não são alterados pela análise final.

- Modelo: $C\,\Delta T = -L_e\,\Delta m_e$ e $\tau = C|\Delta T|/(L_e|dm_e/dt|)$; logo $\tau \propto 1/(L_e\,|dm_e/dt|)$, com $C$ e $\Delta T$ dependentes só do pássaro.
- **H1:** a ordem dos períodos obedece à relação $\tau \propto 1/(L_e\,|dm_e/dt|)$.
- **H2:** $\tau(\text{álcool }99\%) < \tau(\text{álcool }70\%) < \tau(\text{água})$.

As análises de constância de $K = C|\Delta T| = \tau\,L\,r$, de efeito da taxa dentro do mesmo pássaro (efeitos fixos) e de razões intra-filmagem são **resultados de discussão** que explicam por que H1 e H2 não se confirmaram. Não são novas hipóteses. Ver `CURRENT_STATE.md`.

## 2. Escopo e localização

- A implementação final reside em `final/`. Não mover os módulos para a raiz do repositório sem autorização.
- `parcial/` é registro histórico imutável e não é base de código. Não consultar, editar ou integrar seu conteúdo, exceto se o usuário pedir explicitamente contexto histórico.
- Dados brutos em `final/dados/`, `final/dados_exemplo/` e `final/dados_old/` são somente leitura.
- Cada subpasta direta de `final/dados/` representa uma filmagem independente. Não misturar observações em ajustes/estatísticas individuais.
- `final/dados_old/` é uma cópia anterior dos CSVs; não é entrada padrão.
- `final/dados_exemplo/` é referência estrutural reduzida, não validação científica.

## 3. Arquitetura

Os seis módulos ficam em `final/`:

```text
final/
  analisar.py       # CLI, descoberta, leitura e validação de filmagens
  pipeline.py       # orquestra uma filmagem
  periodos.py       # eventos, períodos e estatísticas de período
  massa.py          # ajustes da massa e taxas de variação
  graficos.py       # visualizações a partir de resultados calculados
  relatorio.py      # exportação de tabelas e resumos
  dados/
  dados_exemplo/
  dados_old/
  resultados/       # saída gerada; não é dado bruto
```

Responsabilidades:

**`analisar.py`**
- Interpretar argumentos da CLI.
- Validar diretórios e parâmetros.
- Descobrir subpastas de filmagem.
- Ler e validar os quatro CSVs obrigatórios.
- Processar cada filmagem isoladamente; avisar e continuar após erro individual.
- Não conter cálculos científicos nem código de gráficos.

**`pipeline.py`**
- Orquestrar o processamento de uma filmagem.
- Receber dados carregados e parâmetros explicitamente.
- Chamar os módulos de cálculo e apresentação.
- Não duplicar leitura nem cálculos.

**`periodos.py`**
- Calcular períodos entre eventos manuais consecutivos.
- Construir tabela de ciclos e associar massa interpolada no ponto médio, quando possível.
- Calcular estatísticas globais e por janela.
- Não detectar automaticamente mergulhos a partir do sinal do Tracker.

**`massa.py`**
- Ajustar modelo linear global \(m(t)=a+bt\).
- Calcular resíduos e diagnósticos.
- Calcular ajustes locais em janelas fixas, quando houver pontos suficientes.
- Quando \(b<0\), reportar taxa positiva de perda \(-b\) g/s e \(-60b\) g/min. Para \(b\geq0\), reportar a inclinação sem chamá-la de taxa positiva de evaporação.
- Não suavizar nem alterar observações.

**`graficos.py`**
- Gerar visualizações a partir de tabelas e parâmetros calculados.
- Não recalcular períodos, ajustes ou estatísticas.
- Incluir unidades e identificação da filmagem; salvar em sua pasta de resultados.

**`relatorio.py`**
- Exportar CSVs derivados e resumos.
- Não repetir cálculos.
- Preservar precisão numérica nos arquivos; arredondar apenas para apresentação.

## 4. Formato real dos dados

Os cabeçalhos abaixo foram verificados no pacote recebido. A implementação deve aceitá-los sem renomear ou editar os dados originais.

Cada filmagem contém:

### `tracker.csv`

Colunas: `tempo_seg`, `angulo_deg`.
- `tempo_seg`: tempo em segundos.
- `angulo_deg`: ângulo em graus.
- Uma linha por observação angular do Tracker.

### `massa.csv`

Colunas: `tempo_seg`, `massa_g`.
- `tempo_seg`: instante da leitura em segundos.
- `massa_g`: massa em gramas.
- O intervalo entre leituras pode variar; usar os tempos registrados, nunca criar frequência fixa fictícia.

### `mergulhadas.csv`

Colunas: `tempo_seg`, `angulo_deg`.
- Cada linha representa um mergulho genuíno selecionado manualmente pelo pesquisador.
- `tempo_seg` é o instante usado para calcular os períodos.
- `angulo_deg` registra o ângulo associado ao evento.
- Não existe coluna `evento_id` nos arquivos atuais. Se for necessário identificar eventos, o programa pode gerar identificadores derivados em memória/saída, sem alterar o CSV original.
- Não substituir seleção manual por detecção automática.

### `condicoes.csv`

Colunas: `liquido`, `dia`, `temperatura_c`, `umidade_pct`.
- Exatamente uma linha por filmagem.
- `liquido`: identificação textual do líquido.
- `dia`: texto livre (data, sessão ou rótulo).
- `temperatura_c`: temperatura em °C.
- `umidade_pct`: umidade relativa em %.
- Não inferir séries temporais a partir de um único registro. Explicitar aproximação de condições constantes quando adotada.

O conjunto atual possui nove filmagens em `final/dados/`, três por condição nominal. O nome da pasta é identificador, não fonte autoritativa de metadados.

## 5. Validação

Implementada em `final/analisar.py` (Prioridade 1). Validação em memória; nenhum arquivo é criado, alterado ou corrigido. O `.trk` nunca é lido. Cada CSV é lido uma única vez por filmagem.

**Erros** (a filmagem é inválida e não é processada):
- arquivo ausente, vazio, sem linhas de dados, não UTF-8 ou não legível;
- cabeçalho diferente do esperado (exato, na mesma ordem): `tracker.csv` = `tempo_seg,angulo_deg`; `massa.csv` = `tempo_seg,massa_g`; `mergulhadas.csv` = `tempo_seg,angulo_deg`; `condicoes.csv` = `liquido,dia,temperatura_c,umidade_pct`;
- número de campos inconsistente em alguma linha;
- campo vazio, valor não numérico, `nan` ou `inf` (linha identificada);
- tempos anteriores à origem (0 s), duplicados ou não ordenados (linhas identificadas);
- `tracker.csv` com menos de 2 registros; `massa.csv` com menos de 3 leituras (`MIN_LEITURAS_AJUSTE`); `mergulhadas.csv` com menos de 2 mergulhos (`MIN_MERGULHOS_PARA_PERIODO`);
- `condicoes.csv` com `liquido` fora de `agua`, `alcool 70%`, `alcool 99%` (necessário para o calor latente, `final/constantes.py`);
- `condicoes.csv` com número de linhas diferente de 1, líquido ou dia vazios, temperatura ou umidade não numéricas ou não finitas, umidade fora de [0, 100].

**Avisos** (a filmagem é válida, o aviso é reportado):
- valores com espaços ao redor, aceitos sem alteração;
- mergulhos fora do intervalo de `tracker.csv` ou de `massa.csv` (sem massa interpolada, quando fora da massa);
- ângulo do mergulho a mais de `TOLERANCIA_ANGULO_EVENTO_GRAUS` = 2,0° do ângulo do tracker no mesmo instante.

Mensagens identificam filmagem e arquivo. Uma filmagem inválida não interrompe o lote: falhas inesperadas também são isoladas (status `erro_inesperado`).

Não há correção silenciosa. Problemas de qualidade dos dados que não são erros de formato (saltos de massa, critério de anotação, sincronização temporal) não são verificados aqui; ver `ai-context/REVISAO_QUALIDADE.md`.

## 6. Métodos

### 6.1 Períodos e massa por ciclo

Para eventos consecutivos \(t_i\) e \(t_{i+1}\):

\[
T_i=t_{i+1}-t_i
\]

A tabela de ciclos deve conter, no mínimo:
- índice/identificador derivado do evento inicial e final;
- tempos inicial e final;
- ponto médio temporal;
- período em segundos;
- massa interpolada no ponto médio, se houver suporte.

Interpolar linearmente a massa no ponto médio temporal, somente dentro do domínio coberto por `massa.csv`. Não extrapolar. Sem suporte, deixar ausente e registrar diagnóstico. A massa por ciclo é auxiliar: a variável comparada com o período é o produto L·r (§6.5).

### 6.2 Estatísticas globais

Quando houver ciclos: quantidade, média, desvio-padrão amostral, mínimo e máximo. Informar o número de ciclos e evitar caracterizar estatísticas de amostras pequenas como robustas.

### 6.3 Janelas temporais

- Duração padrão inicial: 200 s, configurável pela CLI.
- Definir janelas a partir da origem temporal do ensaio, com intervalos semiabertos e convenção explícita para o último limite.
- Usar a mesma duração para ajustes locais de massa e agregação temporal de períodos.
- Atribuir cada ciclo à janela que contém seu ponto médio.
- Não escolher janelas após observar os resultados para forçar linearidade.
- Janelas sem dados suficientes devem ter diagnóstico ou ser omitidas por regra documentada.

**Convenção adotada (definida na fundação; implementada em `final/periodos.definir_limites_janelas` e `final/periodos.atribuir_janela`):**

- Origem fixa em 0 s, referência comum dos `tempo_seg`. Não é reancorada por arquivo.
- Janelas `[início, fim)` de duração `L` (padrão 200 s), exceto a última.
- Número de janelas: `N = max(1, floor(t_fim / L))`, em que `t_fim` é o maior instante de `massa.csv` ou `mergulhadas.csv` da própria filmagem. Não é escolhido a partir dos resultados.
- A última janela absorve o resto do ensaio: `[(N-1)·L, t_fim]`, fechada à direita. Ela tem duração entre `L` e `2L`. Assim, um resto de poucos milissegundos após 600 s não gera janela própria.
- Cada ciclo pertence à janela que contém seu ponto médio; instantes fora de `[0, t_fim]`, negativos ou não finitos não pertencem a nenhuma janela.
- Janelas numeradas de 1 a N e sempre listadas nas tabelas, mesmo quando vazias ou insuficientes.
- Decisão tomada pelo pesquisador (2026-11-20): a última janela absorve o resto (alternativa à convenção `ceil`, que criava janelas com uma única leitura). Com os nove conjuntos reais, obtém-se 3 janelas com 9, 10 e 11 leituras de massa cada.

Para cada janela, reportar quantidade de leituras, inclinação, taxa em g/min quando aplicável, R² e diagnóstico da massa; para períodos, quantidade, média, desvio-padrão, mínimo e máximo quando disponíveis.

### 6.4 Ajuste de massa

Modelo principal inicial:

\[
m(t)=a+bt
\]

\(b\) é a variação de massa em g/s. Se \(b<0\), a taxa positiva de perda é:

\[
r=-b\ [g/s], \qquad r_{min}=-60b\ [g/min]
\]

Produzir ajuste global e ajustes locais por janela quando houver pontos suficientes. Mínimos definidos na fundação (`massa.py`): `MIN_LEITURAS_AJUSTE = 3` leituras finitas com tempos distintos para estimar `a` e `b`; janelas abaixo disso recebem o status `leituras_insuficientes`, sem valores ajustados, e permanecem na tabela. `LEITURAS_RECOMENDADAS_AJUSTE = 5`: com 3 ou 4 leituras o ajuste é calculado, mas recebe o diagnóstico `poucos_pontos` (1 grau de liberdade residual ou menos). Calcular resíduos \(m_{obs}-m_{ajustado}\). R² é diagnóstico auxiliar, nunca critério isolado.

Não aplicar filtros, remoção de outliers ou suavização como padrão. Métodos alternativos devem ser complementares e identificados.

### 6.5 Calor latente, produto L·r e comparação dia a dia (decisões de 2026-11-20)

- **Fonte:** NIST Chemistry WebBook e JANAF, 298,15 K, em `final/constantes.py`. Água: ΔvapH 44,00 kJ/mol (M 18,015). Etanol: ΔvapH 42,3 ± 0,4 kJ/mol (M 46,068). Isopropanol: ΔvapH 45 ± 3 kJ/mol (M 60,095).
- **Líquidos (`condicoes.csv`):** `agua`; `alcool 70%` = etanol a **70 % em massa (w/w)** em água; `alcool 99%` = **isopropanol**.
- **L (kJ/kg):** líquido puro, L = ΔvapH/M. Mistura: primário = média das frações mássicas do **vapor** (Raoult ideal, composição inicial, pressões NIST); alternativo = média pela fração do líquido, como sensibilidade. A pressão do isopropanol a 25 °C é extrapolação da equação de Antoine NIST (faixa 330–362 K) e é usada só para a composição do vapor da mistura.
- **Grandeza comparada com o período:** L·r em W, com r = −b (taxa de perda, g/s). IC95% de L·r por propagação de primeira ordem: meia-largura relativa da taxa (IC95% de b) combinada em quadratura com a incerteza de L do NIST. A faixa primário–alternativo da mistura é reportada separadamente, não entra no IC.
- **Incerteza:** IC95% da inclinação (t de Student, n − 2 graus de liberdade); IC95% da média dos períodos (t, n − 1). Não se usa R² como critério.
- **Comparação principal dia a dia:** em cada dia, os três líquidos (um pássaro cada) são comparados entre si, com as condições do próprio dia. Isso isola diferenças de líquido das variações de ambiente. A variação entre dias é reportada à parte, para o efeito do ambiente.
- **Corrida piloto** (figuras 3–6 do relatório parcial, 25,4 °C e 80 %) fica **excluída**; a análise usa as nove filmagens finais.
- **Mergulhos:** a anotação manual não é alterada por esta etapa. O critério formal de mergulho está adiado.
- **Hipóteses:** H1 e H2 (seção 1A) são testadas dia a dia como comparações **descritivas** (n = 3 por dia); a inclinação log–log com três pontos é descritiva, sem inferência. Nenhuma hipótese é declarada validada ou refutada pelo software.
- **Análises de discussão (registradas no código):** (a) efeitos fixos de filmagem da inclinação de log τ contra log(L·r), dentro e entre filmagens (`analise_janelas/efeitos_fixos.csv`); (b) razões τ₃/τ₁ observadas e previstas dentro de cada filmagem (`razoes_intra.csv`); (c) constância de $K = \tau\,(L\,r)$ dentro e entre filmagens (`constancia_K*.csv`); (d) precisão relativa dos IC95% das taxas e dos períodos por janela (`precisao_janelas.csv`); (e) razão água/álcool 99% por dia, observada e prevista por L·r e só pela taxa (`razao_agua_99.csv`).
- **Metadados de filmagem:** `final/metadados_filmagens.csv` registra horário de início (do nome do vídeo) e estado da caixa; um teste confere os horários contra os arquivos `.trk`, que são lidos só para essa conferência.

## 7. Saídas

Implementadas em `final/pipeline.py`, `final/graficos.py` e `final/relatorio.py` (Prioridade 3). Para cada filmagem válida, a CLI grava em `<saida>/<id_da_filmagem>/`:

**Tabelas (CSV, precisão completa; célula vazia = ausente)**
- `periodos.csv`: ciclos entre mergulhos consecutivos, com `evento_inicial`, `evento_final` (posições na ordem do arquivo), `t_inicial_s`, `t_final_s`, `ponto_medio_s`, `periodo_s`, `massa_ponto_medio_g`, `suporte_massa` e `janela` (janela do ponto médio).
- `massa_ajuste.csv`: ajuste linear global (uma linha), com `n_leituras`, `a_g`, `b_g_s`, `tipo_taxa`, `taxa_g_s`, `taxa_g_min`, `r2`, `erro_padrao_b_g_s`, `erro_padrao_residuos_g`, `residuo_max_abs_g`, `status` e `diagnosticos`.
- `massa_residuos.csv`: por leitura, `tempo_seg`, `massa_g`, `massa_ajustada_g` e `residuo_g` (observado menos ajustado).
- `massa_por_janela.csv`: ajuste por janela (`COLUNAS_AJUSTE_JANELA`), uma linha por janela.
- `periodo_por_janela.csv`: estatísticas dos períodos por janela, com `status` (`sem_ciclos`, `sem_desvio`, `ok`).
- `resumo.csv`: resumo em formato longo (`grandeza`, `valor`, `unidade`).

**Texto**
- `resumo.txt`: identificação, condições, ensaio, períodos, ajuste de massa, avisos de validação, gráficos gerados e omitidos com motivo, e limitações. Arredondado apenas para leitura humana.

**Gráficos (PNG)**, cada um omitido com motivo registrado em `resumo.txt` quando não há dados suficientes:
- `angulo_mergulhos.png`: ângulo × tempo, com os mergulhos marcados.
- `massa_ajuste.png`: massa × tempo, com a reta do ajuste global, taxa em g/min com IC95% e as fronteiras das janelas.
- `periodo_tempo.png`: período × tempo do ponto médio.

**Colunas adicionadas nesta etapa:** `massa_ajuste.csv` e `resumo.csv` trazem `liquido`, `L_kj_kg`, `L_alternativo_kj_kg`, `L_r_W` (com `L_r_ic95_inf_W` e `L_r_ic95_sup_W`), `L_r_alternativo_W`, IC95% da taxa (`ic95_taxa_g_min_inf/sup`) e IC95% da inclinação (`ic95_b_g_s_inf/sup`). `periodo_por_janela.csv` traz `erro_padrao_media_s` e IC95% da média. `massa_por_janela.csv` traz L·r por janela.

**Comparação entre filmagens** em `<saida>/comparacao/`:
- `por_dia/<dia>/comparacao_dia.csv`: uma linha por líquido, no mesmo dia.
- `por_dia/<dia>/hipoteses_dia.csv`: ordenações observadas e previstas, com notas descritivas.
- `por_dia/<dia>/grafico_massa.png`, `grafico_periodos.png`, `grafico_tau_vs_lr.png`, `grafico_taxas_janelas.png`.
- `entre_dias/variacao_por_liquido.csv` (inclui T e UR de cada filmagem) e `grafico_entre_dias.png`.
- `entre_dias/pares_janela.csv`: pares período–L·r por janela, todas as filmagens (inclui IC95% da taxa e de L·r).
- `entre_dias/razao_agua_99.csv`: razão água/álcool 99% por dia (observada, prevista por L·r, prevista só pela taxa).
- `entre_dias/analise_janelas/`: `efeitos_fixos.csv`, `razoes_intra.csv`, `constancia_K.csv`, `constancia_K_resumo.csv`, `precisao_janelas.csv`, e as figuras `grafico_intra_tau_lr.png`, `grafico_trajetorias.png`, `grafico_razoes_intra.png`, `grafico_constancia_K.png`.
- `leia_me.txt`: o que foi gerado e o que foi omitido, com motivo.

Os diagnósticos por janela ficam nas tabelas `massa_por_janela.csv` e `periodo_por_janela.csv`; não há figura específica para eles.

Regras de gravação: as saídas nunca são gravadas dentro da pasta de dados da filmagem, e o pipeline recusa essa situação. Um arquivo de mesmo nome em `<saida>/<id>/` é sobrescrito, pois é saída derivada de execução anterior. Nenhum outro arquivo é removido.

Leitura exata dos CSVs: use `pd.read_csv(..., float_precision="round_trip")` para reproduzir os valores com precisão total. Em tabelas de uma coluna, ausentes aparecem como `""`.

## 8. CLI

Execução a partir da raiz do repositório:

```bash
python -m final.analisar --diretorio final/dados --saida final/resultados --janela 200
```

- `--diretorio` (padrão: `final/dados`): pasta com as subpastas de filmagem.
- `--saida` (padrão: `final/resultados`): diretório-base dos resultados; não pode estar dentro de `--diretorio`.
- `--janela` (padrão: 200): duração positiva e finita, em segundos.

**Estado atual:** a CLI valida todas as filmagens, processa cada uma válida isoladamente e grava as saídas da seção 7 em `<saida>/<id>/`. Uma filmagem inválida ou com falha de processamento é reportada e não interrompe o lote.

Códigos de saída: 0 se todas as filmagens são válidas e processadas; 1 se alguma é inválida ou falhou; 2 para erro de uso ou de configuração (diretório inexistente, saída dentro dos dados, janela inválida, nenhuma subpasta).

## 9. Contratos entre módulos

Assinaturas e responsabilidades (todas implementadas e testadas até a Prioridade 3):

| Módulo | Funções | Situação |
|---|---|---|
| `periodos.py` | `definir_limites_janelas`, `atribuir_janela`, `construir_ciclos`, `interpolar_massa`, `estatisticas_periodos`, `periodos_por_janela` | implementadas e testadas (Prioridade 2) |
| `massa.py` | `ajustar_linear`, `taxa_de_perda`, `ajustar_janelas` | implementadas e testadas (Prioridade 2) |
| `pipeline.py` | `processar_filmagem(filmagem, duracao_janela_s, pasta_saida)` | implementada (Prioridade 3); `pasta_saida` é a pasta da própria filmagem |
| `graficos.py` | `plotar_angulo_mergulhos`, `plotar_massa_ajuste`, `plotar_periodo_tempo`; comparação: `plotar_comparacao_massa`, `plotar_comparacao_periodos`, `plotar_tau_vs_lr`, `plotar_taxas_janelas`, `plotar_entre_dias`; exceção `DadosInsuficientes(motivo)` | implementada; figuras sem dados suficientes levantam `DadosInsuficientes`; formatação numérica fixa |
| `constantes.py` | `propriedades_liquido`, `l_mistura_kj_kg`, `l_puro_kj_kg`, `pressao_vapor_agua_kpa`, `pressao_vapor_antoine_kpa`, `t_critico_95`, `l_r_watts` | implementada (etapa 4); justificativa: propriedades físicas com fonte, separadas dos cálculos de ajuste |
| `comparacao.py` | `gerar_comparacao(processadas, pasta_saida)`, `analisar_janelas(pares, pasta_saida)` | implementada (etapa 4 e 5); justificativa: comparação entre filmagens não pertence a nenhuma filmagem isolada |
| `tabelas_tex.py` | `exportar(resultados, metadados, saida)`; CLI `python -m final.tabelas_tex` | implementada (etapa 5); justificativa: gera as tabelas do relatório a partir dos resultados, sem recálculo, para que os números do texto venham do código |
| `relatorio.py` | `gravar_tabelas(pasta_saida, tabelas, origem)`, `montar_resumo_texto(info)`, `gravar_resumo_texto(pasta_saida, texto, origem)` | implementada (Prioridade 3); `origem` bloqueia escrita dentro dos dados |
| `analisar.py` | `main`, `descobrir_filmagens`, `carregar_filmagem`, `validar_lote`, `Problema`, `ErroFilmagem` | implementadas e testadas (Prioridades 1 e 3) |

Retornos implementados (Prioridade 2):

- `construir_ciclos(mergulhadas, massa)`: DataFrame com `evento_inicial`, `evento_final` (posições 1-based na ordem do arquivo; não lidas do CSV), `t_inicial_s`, `t_final_s`, `ponto_medio_s`, `periodo_s`, `massa_ponto_medio_g` (NaN sem suporte) e `suporte_massa`. Menos de 2 mergulhos: tabela vazia com as mesmas colunas.
- `interpolar_massa(tempos_massa, massas, tempos_consulta)`: interpolação linear, NaN fora de `[primeira, última leitura]` ou para entradas não finitas.
- `estatisticas_periodos(periodos_s)`: `n`, `media_s`, `desvio_padrao_s` (amostral, ausente com menos de 2 períodos), `minimo_s`, `maximo_s`.
- `periodos_por_janela(ciclos, limites)`: uma linha por janela, com `n_ciclos` e estatísticas, e `status` = `sem_ciclos` | `sem_desvio` | `ok`.
- `ajustar_linear(tempos_s, massas_g, min_leituras=3)`: `a_g`, `b_g_s`, `r2`, `erro_padrao_b_g_s`, `erro_padrao_residuos_g` (`sqrt(SSres/(n-2))`), `residuo_max_abs_g`, `residuos_g` (observado menos ajustado), `status` (`ok` | `leituras_insuficientes` | `sem_variacao_temporal`), `diagnosticos`. Diagnósticos: `poucos_pontos`, `massa_constante`, `sem_graus_de_liberdade`.
- `taxa_de_perda(b_g_s)`: `tipo_taxa` = `perda` (b<0, com `taxa_g_s = -b` e `taxa_g_min = -60b`) | `inclinacao_nao_negativa` (b≥0, taxas ausentes) | `indefinido`.
- `ajustar_janelas(massa, limites, min_leituras=3)`: uma linha por janela, com as colunas de `COLUNAS_AJUSTE_JANELA`.

Convenção de importação: os módulos estão em `final/`, que é um pacote Python. Importar sempre como `from final.periodos import ...`; execução pela raiz do repositório com `python -m final.analisar`. Os testes configuram a raiz do repositório em `pytest.ini` (`pythonpath = .`).

Filmagem como dicionário (contrato entre `analisar.py` e `pipeline.py`): chaves `id` (str), `pasta` (Path), `tracker`, `massa`, `mergulhadas` (DataFrames com as colunas do cabeçalho real, valores `float`), `condicoes` (dicionário com `liquido`, `dia`, `temperatura_c`, `umidade_pct`) e `avisos` (lista de `Problema`). `carregar_filmagem` levanta `ErroFilmagem(pasta, problemas)` com todos os problemas quando há erro; `Problema` tem `arquivo`, `gravidade` (`"erro"` ou `"aviso"`) e `mensagem`. `validar_lote(pastas)` devolve, para cada pasta, `id`, `pasta`, `status` (`valida`, `invalida`, `erro_inesperado`), `filmagem` e `problemas`. Não há classe compartilhada, para evitar importações circulares.

- `analisar.py` lê/valida cada filmagem uma vez.
- Dados e metadados carregados são passados explicitamente ao pipeline.
- `pipeline.py` coordena funções e recebe resultados estruturados.
- `periodos.py` e `massa.py` recebem DataFrames/arrays e retornam tabelas/dicionários.
- `graficos.py` recebe resultados prontos.
- `relatorio.py` recebe resultados prontos e grava arquivos.
- Evitar importações circulares.
- Definir nomes exatos de funções e estruturas na implementação, docstrings e testes.

## 10. Testes mínimos

Criar testes para períodos, interpolação sem extrapolação, ajuste linear sintético, conversão/sinal da taxa, limites de janelas, dados insuficientes, tempos duplicados/desordenados, múltiplas filmagens, continuidade após falha individual e geração de saídas. Dados sintéticos validam o código, não substituem validação científica com dados reais.

## 11. Critérios de conclusão

A primeira versão será funcional quando processar uma e várias filmagens, isolar falhas, gerar tabelas/gráficos aplicáveis, possuir testes para cálculos e casos-limite, documentar dependências/execução e preservar integralmente os dados brutos e `parcial/`.
