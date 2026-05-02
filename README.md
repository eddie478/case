# Dashboard de Análise de Ações Brasileiras — B3

Projeto de portfólio focado em **análise quantitativa + visualização de dados**, com dados de ações brasileiras e benchmark do Ibovespa.

## Objetivo

Construir um fluxo completo de análise para currículo, cobrindo:
- Coleta e tratamento de dados históricos diários de ações da B3.
- Cálculo de retorno acumulado, volatilidade anualizada e correlação.
- Comparação mensal de setores contra o Ibovespa.
- Visualização de risco x retorno por ativo.
- Heatmap de sazonalidade setorial ao longo dos 12 meses.
- Exportação de tabelas para consumo no Power BI.

## Stack

- Python
- pandas
- numpy
- matplotlib
- seaborn
- yfinance
- Power BI (camada final de dashboard)

## Ativos analisados

- PETR4.SA (Energia)
- VALE3.SA (Mineração)
- ITUB4.SA (Bancário)
- BBAS3.SA (Bancário)
- BBDC4.SA (Bancário)
- ABEV3.SA (Consumo)
- WEGE3.SA (Indústria)
- MGLU3.SA (Varejo)
- LREN3.SA (Varejo)
- RENT3.SA (Serviços)

Benchmark:
- ^BVSP (Ibovespa)

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

## Saídas geradas

### Visuais (`visuals/`)
- `retorno_acumulado_vs_ibov.png`
- `risco_retorno_quadrantes.png`
- `heatmap_correlacao.png`
- `sazonalidade_setorial_heatmap.png`
- `setores_vs_ibov_mensal.png`

### Dados para Power BI (`data/processed/`)
- `precos_diarios.csv`
- `retornos_diarios.csv`
- `metricas_ativos.csv`
- `correlacao_ativos.csv`
- `retorno_mensal_setores.csv`
- `retorno_mensal_ibov.csv`

## Sugestão de Dashboard no Power BI

Páginas recomendadas:
1. **Visão Geral**: KPIs de retorno acumulado médio, volatilidade média e melhor/pior ativo.
2. **Risco x Retorno**: scatter com quadrantes e filtro por setor.
3. **Correlação**: matriz/heatmap por ativo.
4. **Sazonalidade Setorial**: heatmap por mês e setor.
5. **Setores vs Ibovespa**: colunas mensais comparativas.

Filtros:
- Ativo
- Setor
- Período

## Resultado para currículo (resumo pronto)

> Desenvolvi um projeto de análise de ações da B3 com Python e Power BI, tratando dados históricos de 10 ativos do Ibovespa, calculando retorno acumulado, volatilidade anualizada e correlação com benchmark (^BVSP). Estruturei comparativos mensais por setor, construí visualizações de risco x retorno e sazonalidade em heatmaps, e publiquei uma base analítica pronta para dashboard interativo com filtros por ativo, setor e período.
