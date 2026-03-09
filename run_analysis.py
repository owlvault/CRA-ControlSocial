import pandas as pd
import numpy as np
import os
import glob
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from bertopic import BERTopic
from hdbscan import HDBSCAN
from umap import UMAP
from sklearn.metrics.pairwise import cosine_similarity
import warnings
warnings.filterwarnings('ignore')

print("Fase 1: Ingesta y Preprocesamiento de Datos")
import shutil
original_xlsb = r"DataInput\Observaciones 2026-03-04.xlsb"
temp_xlsb = r"DataInput\temp_observaciones.xlsb"
shutil.copy2(original_xlsb, temp_xlsb)
df = pd.read_excel(temp_xlsb, sheet_name="Hoja1", engine="pyxlsb", usecols="D,E,J,Q")
try:
    os.remove(temp_xlsb)
except Exception as e:
    pass

# Make sure we use the expected col names
df.columns = ["ID", "Radicado", "Pregunta", "Actividad Verificada"]

df.dropna(subset=['Pregunta'], inplace=True)
df['Pregunta'] = df['Pregunta'].astype(str).str.strip().str.lower()
df = df[df['Pregunta'] != ""]

docs = df['Pregunta'].tolist()
print(f"Total de preguntas a analizar: {len(docs)}")

print("Fase 2: Análisis Topológico y Clustering (BERTopic)")
embedding_model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

umap_model = UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric='cosine', random_state=42)
hdbscan_model = HDBSCAN(min_cluster_size=10, metric='euclidean', cluster_selection_method='eom', prediction_data=True)

topic_model = BERTopic(
    embedding_model=embedding_model,
    umap_model=umap_model,
    hdbscan_model=hdbscan_model,
    calculate_probabilities=False,
    verbose=True
)

print("Entrenando BERTopic...")
topics, probs = topic_model.fit_transform(docs)
df['ID_Topic'] = topics
topic_info = topic_model.get_topic_info()
topic_name_mapping = dict(zip(topic_info['Topic'], topic_info['Name']))
df['Nombre_Topic'] = df['ID_Topic'].map(topic_name_mapping)

print("Fase 3: Sistema RAG y Mapeo con la Resolución (PDFs)")
pdf_dir = r"..\Part-Respone\datainput\NMT Aseo Garndes pdfs"
pdf_files = glob.glob(os.path.join(pdf_dir, "*.pdf"))

all_chunks = []
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

for pdf_path in pdf_files:
    print(f"Cargando {os.path.basename(pdf_path)}")
    try:
        loader = PyPDFLoader(pdf_path)
        pages = loader.load()
        chunks = text_splitter.split_documents(pages)
        all_chunks.extend(chunks)
    except Exception as e:
        print(f"Error leyendo {pdf_path}: {e}")

print(f"Generando embeddings para {len(all_chunks)} chunks de los PDFs...")
chunk_texts = [chunk.page_content for chunk in all_chunks]
chunk_embeddings = embedding_model.encode(chunk_texts, show_progress_bar=True)

print("Calculando similitud del coseno...")
topic_rep_embeddings = {}
for topic_id in set(topics):
    if topic_id == -1:
        continue
    topic_words = topic_model.get_topic(topic_id)
    topic_text = " ".join([word for word, _ in topic_words])
    topic_rep_embeddings[topic_id] = embedding_model.encode(topic_text)

topic_to_chunk_idx = {}
topic_to_score = {}
threshold = 0.3

for topic_id, rep_emb in topic_rep_embeddings.items():
    sims = cosine_similarity([rep_emb], chunk_embeddings)[0]
    best_idx = np.argmax(sims)
    best_score = sims[best_idx]
    
    if best_score >= threshold:
         topic_to_chunk_idx[topic_id] = best_idx
         topic_to_score[topic_id] = best_score
    else:
         topic_to_chunk_idx[topic_id] = -1
         topic_to_score[topic_id] = best_score

def get_pdf_metadata(topic_id):
    if topic_id == -1:
        return "Sin mapeo directo", 0.0
    idx = topic_to_chunk_idx.get(topic_id, -1)
    if idx == -1:
        return "Sin mapeo directo", round(topic_to_score.get(topic_id, 0.0), 4)
    chunk = all_chunks[idx]
    source = os.path.basename(chunk.metadata.get('source', 'Unknown'))
    page = chunk.metadata.get('page', 0)
    return f"{source} (Pág {page})", round(topic_to_score.get(topic_id, 0.0), 4)

df['Seccion_Resolucion_Mapeada'], df['Score_Similitud'] = zip(*df['ID_Topic'].apply(get_pdf_metadata))

print("Fase 4: Generación de Entregables")
df['Nivel_de_Criticidad'] = pd.cut(df['Score_Similitud'], bins=[-1, 0.3, 0.6, 1.0], labels=['Baja', 'Media', 'Alta'])

output_path = "Analisis_Observaciones_Tarifas.xlsx"
df.to_excel(output_path, index=False)
print(f"Archivo exportado a {output_path}")

topic_model.save("bertopic_model_dir", serialization="safetensors", save_ctfidf=True)
print("Modelo guardado para ser cargado en app.py")
