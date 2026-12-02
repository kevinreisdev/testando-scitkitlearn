"""
Camada de dados e modelo.

Separada da interface para poder ser testada e reutilizada
sem depender do Streamlit.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

# Colunas obrigatórias no CSV enviado
REQUIRED_COLUMNS = {"vendas", "mes"}
MIN_ROWS = 3


@dataclass
class ForecastResult:
    """Agrupa tudo que a interface precisa exibir."""
    model: LinearRegression
    r2: float
    mae: float
    history: pd.DataFrame   # dados reais + valores ajustados pelo modelo
    forecast: pd.DataFrame  # meses futuros + vendas previstas


def load_and_validate(file) -> pd.DataFrame:
    """Lê o CSV, padroniza colunas e valida o conteúdo."""
    # sep=None detecta automaticamente "," ou ";" (comum em Excel pt-BR)
    df = pd.read_csv(file, sep=None, engine="python")
    df.columns = df.columns.str.strip().str.lower()

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Colunas ausentes no CSV: {', '.join(sorted(missing))}")

    # Converte para número; valores inválidos viram NaN e são descartados
    df = df[["mes", "vendas"]].apply(pd.to_numeric, errors="coerce").dropna()

    if len(df) < MIN_ROWS:
        raise ValueError(f"São necessárias pelo menos {MIN_ROWS} linhas válidas.")

    return df.sort_values("mes").reset_index(drop=True)


def train_and_forecast(df: pd.DataFrame, horizon: int) -> ForecastResult:
    """Treina uma regressão linear (vendas ~ mes) e projeta os próximos meses."""
    X = df[["mes"]].to_numpy()
    y = df["vendas"].to_numpy()

    model = LinearRegression().fit(X, y)
    fitted = model.predict(X)

    # Meses futuros a partir do último mês observado
    last_month = int(df["mes"].max())
    future_months = np.arange(last_month + 1, last_month + horizon + 1).reshape(-1, 1)
    predictions = model.predict(future_months)

    history = df.assign(ajuste=np.round(fitted, 2))
    forecast = pd.DataFrame({
        "mes": future_months.ravel(),
        "vendas_previstas": np.round(predictions, 2),
    })

    return ForecastResult(
        model=model,
        r2=r2_score(y, fitted),
        mae=mean_absolute_error(y, fitted),
        history=history,
        forecast=forecast,
    )