"""
Interface Streamlit para previsão de vendas a partir de um CSV.
Execute com:  streamlit run app.py
"""
import pandas as pd
import streamlit as st

from model import load_and_validate, train_and_forecast

# ---------------------------------------------------------------------------
# Configuração da página
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Previsão de Vendas", page_icon="📈", layout="wide")

SAMPLE_CSV = "vendas,mes\n100,1\n200,2\n300,3\n400,4\n500,5\n600,6\n700,7\n800,8\n"


# ---------------------------------------------------------------------------
# Componentes da interface
# ---------------------------------------------------------------------------
def render_sidebar():
    """Upload do arquivo e parâmetros da previsão."""
    with st.sidebar:
        st.header("⚙️ Configurações")
        uploaded = st.file_uploader("CSV com as colunas `vendas` e `mes`", type="csv")
        horizon = st.slider("Meses a prever", min_value=1, max_value=24, value=6)

        st.divider()
        st.download_button(
            "⬇️ Baixar CSV de exemplo",
            data=SAMPLE_CSV,
            file_name="vendas_exemplo.csv",
            mime="text/csv",
            use_container_width=True,
        )
    return uploaded, horizon


def render_empty_state():
    """Tela inicial antes do upload."""
    st.info("👈 Envie um CSV na barra lateral para começar.")
    st.markdown("**Formato esperado:**")
    st.code(SAMPLE_CSV, language="csv")


def render_metrics(result):
    """Cartões com a qualidade e a tendência do modelo."""
    slope = result.model.coef_[0]
    intercept = result.model.intercept_

    c1, c2, c3 = st.columns(3)
    c1.metric("R²", f"{result.r2:.3f}", help="1.0 = ajuste perfeito aos dados")
    c2.metric("Erro médio (MAE)", f"{result.mae:,.2f}")
    c3.metric("Tendência", f"{slope:+,.2f} / mês")

    st.caption(f"Equação do modelo: **vendas = {slope:,.2f} × mês + {intercept:,.2f}**")


def build_chart_data(result) -> pd.DataFrame:
    """Une histórico, ajuste e previsão em um único DataFrame indexado por mês."""
    history = result.history.set_index("mes").rename(
        columns={"vendas": "Real", "ajuste": "Ajuste do modelo"}
    )
    forecast = result.forecast.set_index("mes").rename(
        columns={"vendas_previstas": "Previsão"}
    )
    # Liga a linha de previsão ao último ponto ajustado (evita "buraco" no gráfico)
    last = history.index.max()
    forecast.loc[last, "Previsão"] = history.loc[last, "Ajuste do modelo"]

    return pd.concat([history, forecast]).sort_index()


def render_results(df, result):
    """Abas com gráfico, previsão e dados enviados."""
    tab_chart, tab_forecast, tab_data = st.tabs(["📈 Gráfico", "🔮 Previsão", "🗂️ Dados"])

    with tab_chart:
        st.line_chart(build_chart_data(result))

    with tab_forecast:
        st.dataframe(result.forecast, hide_index=True, use_container_width=True)
        st.download_button(
            "⬇️ Baixar previsão (CSV)",
            data=result.forecast.to_csv(index=False),
            file_name="previsao_vendas.csv",
            mime="text/csv",
        )

    with tab_data:
        st.dataframe(df, hide_index=True, use_container_width=True)
        st.caption(f"{len(df)} linhas válidas carregadas.")


# ---------------------------------------------------------------------------
# Fluxo principal
# ---------------------------------------------------------------------------
def main():
    st.title("📈 Previsão de Vendas")
    st.write("Envie seu histórico mensal e veja a projeção com regressão linear.")

    uploaded, horizon = render_sidebar()

    if uploaded is None:
        render_empty_state()
        return

    try:
        df = load_and_validate(uploaded)
    except ValueError as err:
        st.error(f"❌ {err}")
        st.stop()
    except Exception:
        st.error("❌ Não foi possível ler o arquivo. Verifique se é um CSV válido.")
        st.stop()

    result = train_and_forecast(df, horizon)
    render_metrics(result)
    render_results(df, result)


if __name__ == "__main__":
    main()