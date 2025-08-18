import streamlit as st
import pandas as pd
import plotly.express as px
import pydeck as pdk

st.set_page_config(
    page_title="Focos de Calor no Brasil - 2024",
    page_icon="🔥",
    layout="wide"
)

MESES_PT = {
    1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
    5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
    9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"
}
MESES_ORDEM = list(MESES_PT.values())

@st.cache_data(show_spinner=False)
def load_data(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    col_map = {
        "riscofogo": "risco_fogo",
        "diasemchuva": "numero_dias_sem_chuva",
        "datahora": "data_pas",
    }
    for old, new in col_map.items():
        if old in df.columns and new not in df.columns:
            df.rename(columns={old: new}, inplace=True)
    if "data_pas" in df.columns:
        df["data_pas"] = pd.to_datetime(df["data_pas"], errors="coerce")
    else:
        st.warning("Coluna 'data_pas' não encontrada. Verifique o CSV.")
        df["data_pas"] = pd.NaT
    df["ano"] = df["data_pas"].dt.year
    df["mes"] = df["data_pas"].dt.month
    df["mes_nome"] = df["mes"].map(MESES_PT)
    for col in ["estado", "municipio", "bioma", "latitude", "longitude"]:
        if col not in df.columns:
            df[col] = pd.NA
    return df

def kpi_card(label: str, value, help_text: str = ""):
    st.metric(label, value)
    if help_text:
        st.caption(help_text)

st.sidebar.title("🔎 Filtros")
csv_path = st.sidebar.text_input(
    "Caminho do CSV",
    value="focos_br_todos-sats_2024.csv"
)
df = load_data(csv_path)
estados = ["Todos os Estados"] + sorted([e for e in df["estado"].dropna().unique()])
estado_sel = st.sidebar.selectbox("Estado", estados, index=0)
amostra_mapa = st.sidebar.number_input(
    "Amostra para o mapa", min_value=1000, max_value=100000, step=1000, value=50000
)
st.sidebar.markdown("---")
st.sidebar.markdown("**Observação:** Os dados representam *focos de calor* e não área queimada.")

st.title("🔥 Focos de Calor no Brasil — 2024")
st.markdown("""
Este dashboard interativo permite explorar os **focos de calor** detectados por satélites no Brasil ao longo de **2024**.
Os dados são provenientes do **INPE**.  
**Atenção:** um *foco de calor* indica uma anomalia térmica e **não** é sinônimo direto de incêndio florestal ou área queimada.
""")

if estado_sel != "Todos os Estados":
    df_filt = df[df["estado"] == estado_sel].copy()
else:
    df_filt = df.copy()

col1, col2, col3 = st.columns(3)
with col1:
    total_focos = int(df_filt.shape[0])
    kpi_card("Total de Focos (seleção)", f"{total_focos:,}".replace(",", "."))
with col2:
    if df_filt["bioma"].notna().any():
        bioma_top = df_filt["bioma"].value_counts().idxmax()
        kpi_card("Bioma mais afetado", bioma_top)
    else:
        kpi_card("Bioma mais afetado", "—")
with col3:
    if df_filt["municipio"].notna().any():
        kpi_card("Municípios afetados", f"{df_filt['municipio'].nunique():,}".replace(",", "."))
    else:
        kpi_card("Municípios afetados", "—")

st.markdown("---")

to_map = df_filt[["latitude", "longitude"]].dropna()
if not to_map.empty:
    if to_map.shape[0] > amostra_mapa:
        to_map = to_map.sample(amostra_mapa, random_state=42)
    st.map(to_map, latitude="latitude", longitude="longitude", size=3)
else:
    st.info("Sem coordenadas válidas para exibir o mapa com o filtro atual.")

st.markdown("---")

st.subheader("📈 Focos por Mês (Sazonalidade)")
temporal = (
    df_filt.dropna(subset=["mes"])
          .groupby("mes", as_index=False)
          .size()
          .rename(columns={"size": "focos"})
)
temporal["mes_nome"] = temporal["mes"].map(MESES_PT)
temporal = temporal.sort_values("mes").set_index("mes_nome")["focos"].reindex(MESES_ORDEM).fillna(0).astype(int)
st.bar_chart(temporal)

st.markdown("---")

st.subheader("📊 Top 10 Estados com Mais Focos")
top_estados = df_filt['estado'].value_counts().head(10)
fig_estados = px.bar(top_estados, x=top_estados.index, y=top_estados.values,
                     labels={'x':'Estado', 'y':'Quantidade de Focos'},
                     title="Top 10 Estados")
st.plotly_chart(fig_estados)

st.subheader("📊 Top 10 Biomas com Mais Focos")
top_biomas = df_filt['bioma'].value_counts().head(10)
fig_biomas = px.bar(top_biomas, x=top_biomas.index, y=top_biomas.values,
                    labels={'x':'Bioma', 'y':'Quantidade de Focos'},
                    title="Top 10 Biomas")
st.plotly_chart(fig_biomas)
