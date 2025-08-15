import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Dashboard de Queimadas 2024", layout="wide")
st.title("Dashboard de Focos de Calor no Brasil - 2024")
st.write("Análise e visualização interativa dos focos de calor detectados em 2024.")

@st.cache_data
def load_data():
    df = pd.read_csv("focos_br_todos-sats_2024.csv")
    return df

df = load_data()

st.header("📊 3. Wrangling")
st.subheader("Informações gerais do dataset")
st.write("Shape:", df.shape)
st.write("Tipos de dados:")
st.write(df.dtypes)

st.write("Valores nulos por coluna:")
st.write(df.isnull().sum())

duplicados = df.duplicated().sum()
st.write(f"Linhas duplicadas: {duplicados}")
if duplicados > 0:
    st.write("Removendo duplicados exatos...")
    df = df.drop_duplicates()

df["data_pas"] = pd.to_datetime(df["data_pas"], errors="coerce")
df["mes"] = df["data_pas"].dt.month
df["dia_semana"] = df["data_pas"].dt.day_name(locale="pt_BR.utf8")

st.subheader("Estatísticas descritivas")
st.write(df[["numero_dias_sem_chuva", "precipitacao", "risco_fogo", "frp"]].describe())

st.header("🔍 4. Análise Exploratória de Dados (EDA)")

st.subheader("Sazonalidade - Focos por mês")
focos_mes = df.groupby("mes").size()
fig, ax = plt.subplots()
focos_mes.plot(kind="line", marker="o", ax=ax)
ax.set_xlabel("Mês")
ax.set_ylabel("Qtd. de Focos")
st.pyplot(fig)

st.subheader("Top 10 Estados com mais focos")
top_estados = df["estado"].value_counts().head(10)
fig, ax = plt.subplots()
top_estados.plot(kind="bar", ax=ax)
ax.set_xlabel("Estado")
ax.set_ylabel("Qtd. de Focos")
st.pyplot(fig)
st.write(top_estados)

st.subheader("Distribuição por Bioma")
bioma_counts = df["bioma"].value_counts()
fig, ax = plt.subplots()
bioma_counts.plot(kind="bar", ax=ax)
ax.set_xlabel("Bioma")
ax.set_ylabel("Qtd. de Focos")
st.pyplot(fig)

st.subheader("Distribuição Geográfica (amostra de até 50 mil pontos)")
st.map(df.sample(min(50000, len(df)))[["latitude", "longitude"]])

st.header("📈 5. Dashboard Interativo")

estados = ["Todos"] + sorted(df["estado"].dropna().unique())
estado_sel = st.sidebar.selectbox("Selecione o Estado", estados)

if estado_sel != "Todos":
    df_filtrado = df[df["estado"] == estado_sel]
else:
    df_filtrado = df

total_focos = len(df_filtrado)
bioma_top = df_filtrado["bioma"].value_counts().idxmax() if not df_filtrado.empty else "-"
estado_top = df["estado"].value_counts().idxmax() if not df.empty else "-"

col1, col2, col3 = st.columns(3)
col1.metric("Total de Focos", total_focos)
col2.metric("Bioma Mais Afetado", bioma_top)
col3.metric("UF com Mais Focos", estado_top)

st.subheader("Mapa dos Focos (filtrado)")
st.map(df_filtrado[["latitude", "longitude"]])

st.subheader("Focos por Mês (filtrado)")
focos_mes_filt = df_filtrado.groupby("mes").size()
fig, ax = plt.subplots()
focos_mes_filt.plot(kind="bar", ax=ax)
ax.set_xlabel("Mês")
ax.set_ylabel("Qtd. de Focos")
st.pyplot(fig)

st.subheader("Tabela Detalhada")
st.dataframe(
    df_filtrado[
        ["data_pas", "municipio", "bioma", "estado", "satelite", "risco_fogo"]
    ].sort_values("data_pas", ascending=False)
)
