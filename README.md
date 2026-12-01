# Passarinho bebedor: período do mergulho e taxa de evaporação

Análise das nove filmagens do experimento (água, etanol 70 % em massa, isopropanol 99 %; três dias).

| Caminho | Conteúdo |
|---|---|
| `final/analisar.py` | CLI: validação, processamento, tabelas e figuras |
| `final/pipeline.py`, `massa.py`, `curva.py`, `periodos.py`, `incertezas.py`, `constantes.py` | Cálculos |
| `final/figuras.py`, `final/tabelas.py` | Saídas |
| `final/dados/` | Entradas (somente leitura) |
| `final/resultados/` | Saídas geradas |
| `relatorio/` | Relatório (`main.tex`) com tabelas e figuras geradas |
| `tests/` | Testes (76) |
| `ai-context/` | Especificação, estado e contexto do experimento |
| `parcial/` | Relatório parcial (não modificar) |

## Uso

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest
python -m final.analisar --diretorio final/dados --saida final/resultados --relatorio relatorio
```

## Limitações principais

Um pássaro por líquido, usado nos três dias; imersão à mão e carga de líquido não medida; umidade medida fora da caixa; massa lida a cada 20 s, com ruído da mesma ordem da perda por ciclo; anotação manual dos mergulhos; calor latente da mistura de referência, sem incerteza estimada. Ver `relatorio/main.tex`.
