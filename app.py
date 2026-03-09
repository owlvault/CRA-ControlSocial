import streamlit as st
import pandas as pd
import networkx as nx
import plotly.express as px
import plotly.graph_objects as go
from bertopic import BERTopic
import sentence_transformers

st.set_page_config(layout="wide", page_title="Dashboard CRA Control Social")
st.title("Análisis Topológico y Semántico de Observaciones Ciudadanas")

# Cargar Datos
@st.cache_data(ttl=60)
def load_data():
    try:
        import shutil
        import os
        temp_file = "temp_Analisis.xlsx"
        if os.path.exists("Analisis_Observaciones_Tarifas.xlsx"):
            shutil.copy2("Analisis_Observaciones_Tarifas.xlsx", temp_file)
            df = pd.read_excel(temp_file)
            try:
                os.remove(temp_file)
            except:
                pass
            return df
        else:
            return pd.DataFrame()
    except Exception as e:
        st.error(f"Error cargando el archivo: {e}")
        return pd.DataFrame()

df = load_data()

if df.empty:
    st.warning("Aún no se ha generado el archivo de análisis. Por favor ejecuta el script de análisis primero.")
    st.stop()

# Layout
st.markdown("### Métricas Generales")
col1, col2, col3 = st.columns(3)
col1.metric("Total Observaciones", len(df))
col2.metric("Total Tópicos", df['ID_Topic'].nunique())
mapeadas = len(df[df['Seccion_Resolucion_Mapeada'] != 'Sin mapeo directo'])
col3.metric("Observaciones Mapeadas a PDF", mapeadas)

st.divider()

col_left, col_right = st.columns([1, 1])

with col_left:
    st.subheader("Distribución por Actividad Verificada")
    if 'Actividad Verificada' in df.columns:
        counts = df['Actividad Verificada'].value_counts().reset_index()
        counts.columns = ['Actividad', 'Cantidad']
        fig_bar = px.bar(counts, x='Actividad', y='Cantidad', color='Actividad', title="Volumen por Actividad")
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("No se encontró la columna 'Actividad Verificada'")

with col_right:
    st.subheader("Observaciones por Nivel de Criticidad")
    if 'Nivel_de_Criticidad' in df.columns:
        counts_crit = df['Nivel_de_Criticidad'].value_counts().reset_index()
        counts_crit.columns = ['Criticidad', 'Cantidad']
        fig_pie = px.pie(counts_crit, names='Criticidad', values='Cantidad', title="Criticidad (basada en score de RAG)", color='Criticidad', color_discrete_map={'Alta': 'red', 'Media': 'orange', 'Baja': 'green'})
        st.plotly_chart(fig_pie, use_container_width=True)


st.divider()
st.subheader("Mapa Jerárquico de Impacto (Treemap)")
st.markdown("Reemplazamos el diagrama de flujo por un **Mapa Jerárquico Interactitvo (Treemap)**. \nEsta vista organiza el peso de las quejas por **Documento PDF**, subdividido por los **Tópicos** asociados. Haz clic en cualquier cuadro para hacer **zoom** y ver los detalles con total claridad, sin superposición de texto.")

df_mapped = df[df['Seccion_Resolucion_Mapeada'] != 'Sin mapeo directo']
edges_df = df_mapped.groupby(['Nombre_Topic', 'Seccion_Resolucion_Mapeada']).size().reset_index(name='Peso')

# Limpieza rápida de nombres de tópicos para mejor visibilidad
edges_df['Nombre_Topic_Corto'] = edges_df['Nombre_Topic'].apply(lambda x: x.split('_', 1)[-1] if '_' in x else x)

fig_treemap = px.treemap(
    edges_df,
    path=['Seccion_Resolucion_Mapeada', 'Nombre_Topic_Corto'],
    values='Peso',
    color='Peso',
    color_continuous_scale='Reds',
    title='Volumen de Observaciones: Resolución Oficial -> Tópicos de la Ciudadanía'
)

fig_treemap.update_traces(
    textinfo="label+value+percent parent",
    hovertemplate="<b>%{label}</b><br>Observaciones: %{value}<br>Porcentaje del Padre: %{percentParent:.1%}<extra></extra>",
    marker=dict(line=dict(width=1, color='DarkSlateGrey'))
)

fig_treemap.update_layout(
    height=750,
    margin=dict(l=10, r=10, t=40, b=10)
)
st.plotly_chart(fig_treemap, use_container_width=True)

st.divider()
st.subheader("Mapa Bidimensional de Tópicos (Intertopic Distance Map)")

try:
    topic_model = BERTopic.load("bertopic_model_dir")
    fig = topic_model.visualize_topics()
    st.plotly_chart(fig, use_container_width=True)
except Exception as e:
    st.warning("No se pudo cargar el mapa iterativo de BERTopic. Es posible que el modelo no se haya guardado correctamente o falte la carpeta 'bertopic_model_dir'.")

st.divider()
st.subheader("Vista de Datos Enriquecidos")
st.dataframe(df.head(200))
