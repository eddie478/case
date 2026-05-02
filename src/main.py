from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import yfinance as yf

START_DATE = "2024-01-01"
END_DATE = "2025-01-01"

ASSETS = {
    "PETR4.SA": "Energia",
    "VALE3.SA": "Mineracao",
    "ITUB4.SA": "Bancario",
    "BBAS3.SA": "Bancario",
    "BBDC4.SA": "Bancario",
    "ABEV3.SA": "Consumo",
    "WEGE3.SA": "Industria",
    "MGLU3.SA": "Varejo",
    "LREN3.SA": "Varejo",
    "RENT3.SA": "Servicos",
}
BENCHMARK = "^BVSP"

ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = ROOT / "data" / "processed"
VISUALS_DIR = ROOT / "visuals"


def setup_dirs() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    VISUALS_DIR.mkdir(parents=True, exist_ok=True)


def download_prices(tickers: list[str]) -> pd.DataFrame:
    data = yf.download(tickers, start=START_DATE, end=END_DATE, auto_adjust=True, progress=False)
    closes = data["Close"].copy()

    if isinstance(closes, pd.Series):
        closes = closes.to_frame()

    closes = closes.dropna(how="all")
    return closes


def prepare_long_price_df(prices: pd.DataFrame) -> pd.DataFrame:
    long_df = prices.reset_index().melt(id_vars="Date", var_name="Ticker", value_name="Close")
    long_df["Setor"] = long_df["Ticker"].map(ASSETS).fillna("Benchmark")
    long_df = long_df.dropna(subset=["Close"])
    return long_df


def calculate_metrics(asset_returns: pd.DataFrame) -> pd.DataFrame:
    cumulative_return = (1 + asset_returns).prod() - 1
    annualized_volatility = asset_returns.std() * np.sqrt(252)
    annualized_return = asset_returns.mean() * 252

    metrics = pd.DataFrame(
        {
            "Ticker": cumulative_return.index,
            "Retorno_Acumulado": cumulative_return.values,
            "Volatilidade_Anualizada": annualized_volatility.values,
            "Retorno_Anualizado": annualized_return.values,
            "Setor": [ASSETS[t] for t in cumulative_return.index],
        }
    )
    return metrics.sort_values("Retorno_Acumulado", ascending=False)


def plot_cumulative_returns(cumulative_df: pd.DataFrame) -> None:
    plt.figure(figsize=(14, 7))
    for col in cumulative_df.columns:
        linewidth = 3 if col == BENCHMARK else 1.8
        alpha = 1.0 if col == BENCHMARK else 0.85
        plt.plot(cumulative_df.index, cumulative_df[col], label=col, linewidth=linewidth, alpha=alpha)

    plt.title("Retorno Acumulado: Acoes vs Ibovespa", fontsize=14, weight="bold")
    plt.ylabel("Retorno acumulado")
    plt.xlabel("Data")
    plt.legend(loc="upper left", ncol=2)
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(VISUALS_DIR / "retorno_acumulado_vs_ibov.png", dpi=160)
    plt.close()


def plot_risk_return(metrics: pd.DataFrame) -> None:
    plt.figure(figsize=(11, 7))
    sns.scatterplot(
        data=metrics,
        x="Volatilidade_Anualizada",
        y="Retorno_Anualizado",
        hue="Setor",
        s=180,
        palette="tab10",
    )

    for _, row in metrics.iterrows():
        plt.text(row["Volatilidade_Anualizada"] + 0.002, row["Retorno_Anualizado"] + 0.002, row["Ticker"], fontsize=9)

    x_mid = metrics["Volatilidade_Anualizada"].median()
    y_mid = metrics["Retorno_Anualizado"].median()
    plt.axvline(x_mid, linestyle="--", color="gray", alpha=0.6)
    plt.axhline(y_mid, linestyle="--", color="gray", alpha=0.6)

    plt.title("Risco x Retorno (Quadrantes)", fontsize=14, weight="bold")
    plt.xlabel("Volatilidade anualizada")
    plt.ylabel("Retorno anualizado")
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(VISUALS_DIR / "risco_retorno_quadrantes.png", dpi=170)
    plt.close()


def plot_correlation_heatmap(asset_returns: pd.DataFrame) -> None:
    corr = asset_returns.corr()
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr, cmap="RdYlBu_r", center=0, annot=True, fmt=".2f", linewidths=0.5)
    plt.title("Correlacao entre Ativos", fontsize=14, weight="bold")
    plt.tight_layout()
    plt.savefig(VISUALS_DIR / "heatmap_correlacao.png", dpi=170)
    plt.close()


def sector_monthly_performance(asset_returns: pd.DataFrame, benchmark_returns: pd.Series) -> tuple[pd.DataFrame, pd.Series]:
    monthly_assets = (1 + asset_returns).resample("M").prod() - 1
    monthly_ibov = (1 + benchmark_returns).resample("M").prod() - 1

    sector_map = pd.Series(ASSETS)
    sector_monthly = monthly_assets.T.join(sector_map.rename("Setor")).groupby("Setor").mean().T

    return sector_monthly, monthly_ibov


def plot_sector_vs_ibov(sector_monthly: pd.DataFrame, monthly_ibov: pd.Series) -> None:
    chart = sector_monthly.copy()
    chart["Ibovespa"] = monthly_ibov.values
    chart.index = chart.index.strftime("%Y-%m")

    ax = chart.plot(kind="bar", figsize=(14, 7), width=0.9)
    ax.set_title("Desempenho Mensal: Setores vs Ibovespa", fontsize=14, weight="bold")
    ax.set_xlabel("Mes")
    ax.set_ylabel("Retorno mensal")
    ax.grid(axis="y", alpha=0.2)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(VISUALS_DIR / "setores_vs_ibov_mensal.png", dpi=170)
    plt.close()


def plot_seasonality_heatmap(sector_monthly: pd.DataFrame) -> None:
    seasonality = sector_monthly.copy()
    seasonality["Mes"] = seasonality.index.month
    seasonality = seasonality.groupby("Mes").mean()

    plt.figure(figsize=(11, 6))
    sns.heatmap(seasonality.T, cmap="YlGnBu", annot=True, fmt=".2%", cbar_kws={"label": "Retorno"})
    plt.title("Sazonalidade Setorial (Media por Mes)", fontsize=14, weight="bold")
    plt.xlabel("Mes")
    plt.ylabel("Setor")
    plt.tight_layout()
    plt.savefig(VISUALS_DIR / "sazonalidade_setorial_heatmap.png", dpi=170)
    plt.close()


def export_data(
    prices_long: pd.DataFrame,
    returns_df: pd.DataFrame,
    metrics: pd.DataFrame,
    correlation: pd.DataFrame,
    sector_monthly: pd.DataFrame,
    monthly_ibov: pd.Series,
) -> None:
    prices_long.to_csv(PROCESSED_DIR / "precos_diarios.csv", index=False)

    returns_long = returns_df.reset_index().melt(id_vars="Date", var_name="Ticker", value_name="Retorno_Diario")
    returns_long["Setor"] = returns_long["Ticker"].map(ASSETS).fillna("Benchmark")
    returns_long.to_csv(PROCESSED_DIR / "retornos_diarios.csv", index=False)

    metrics.to_csv(PROCESSED_DIR / "metricas_ativos.csv", index=False)
    correlation.to_csv(PROCESSED_DIR / "correlacao_ativos.csv")

    sector_monthly_export = sector_monthly.copy()
    sector_monthly_export["Data"] = sector_monthly_export.index
    sector_monthly_export.to_csv(PROCESSED_DIR / "retorno_mensal_setores.csv", index=False)

    monthly_ibov.to_frame("Retorno_Mensal_Ibov").reset_index().to_csv(PROCESSED_DIR / "retorno_mensal_ibov.csv", index=False)


def main() -> None:
    setup_dirs()

    tickers = list(ASSETS.keys()) + [BENCHMARK]
    prices = download_prices(tickers)

    returns = prices.pct_change().dropna()
    asset_returns = returns[list(ASSETS.keys())]
    benchmark_returns = returns[BENCHMARK]

    cumulative = (1 + returns).cumprod() - 1

    metrics = calculate_metrics(asset_returns)
    correlation = asset_returns.corr()
    sector_monthly, monthly_ibov = sector_monthly_performance(asset_returns, benchmark_returns)

    prices_long = prepare_long_price_df(prices)

    plot_cumulative_returns(cumulative)
    plot_risk_return(metrics)
    plot_correlation_heatmap(asset_returns)
    plot_sector_vs_ibov(sector_monthly, monthly_ibov)
    plot_seasonality_heatmap(sector_monthly)

    export_data(prices_long, returns, metrics, correlation, sector_monthly, monthly_ibov)

    print("Projeto finalizado. Arquivos em data/processed e visuals/.")


if __name__ == "__main__":
    sns.set_theme(style="whitegrid")
    main()
