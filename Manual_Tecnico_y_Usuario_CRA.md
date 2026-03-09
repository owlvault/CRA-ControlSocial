# 📘 Manual Técnico y de Usuario: Análisis Topológico y Semántico de Observaciones Ciudadanas (CRA)

---

## 📌 1. Introducción y Objetivo del Sistema

Este sistema integral de procesamiento de lenguaje natural (NLP) fue diseñado para la **Comisión de Regulación de Agua Potable y Saneamiento Básico (CRA)**. Su objetivo principal es analizar un volumen masivo de observaciones ciudadanas (~51,000 registros) relacionadas con la propuesta del nuevo marco tarifario de aseo en Colombia.

A través de Inteligencia Artificial, el sistema agrupa automáticamente los miles de comentarios en "Tópicos" de discusión ciudadana, y cruza esta información matemáticamente contra los documentos PDF oficiales de la propuesta regulatoria. El resultado final permite a los analistas de políticas públicas y abogados de la CRA entender con precisión **qué artículos de qué páginas exactas están generando debate público**, optimizando la respuesta a derechos de petición y la posible modificación técnica de la resolución.

---

## ⚙️ 2. Manual Técnico: Metodología del Análisis

El motor del sistema ('Backend') está escrito en Python y emplea un "Pipeline" (flujo) estricto de Procesamiento de Lenguaje Natural avanzado:

### Fase A: Ingesta y Limpieza de Datos (Pandas)

Se lee el archivo original en formato `.xlsb` (Columna J de observaciones). El texto crudo pasa por una estandarización: se eliminan campos vacíos, se pasa el texto a minúsculas, y se remueven caracteres invisibles para facilitar el entendimiento de la red neuronal.

### Fase B: Análisis Topológico y Agrupación (BERTopic)

1. **Vectorización Semántica:** Empleamos el modelo Transformador multilingüe de HuggingFace `paraphrase-multilingual-MiniLM-L12-v2`. Este modelo convierte cada oración escrita por los ciudadanos en un vector matemático (Embedding) de cientos de dimensiones en el espacio basándose en la comprensión del idioma español, no solo contando palabras sueltas.
2. **Reducción UMAP:** Como el espacio vectorial es masivo, el algoritmo **UMAP** (*Uniform Manifold Approximation and Projection*) compacta los datos preservando la información estructural clave de la cercanía entre los reclamos, de acuerdo a sus distancias semánticas.
3. **Clustering Denso (HDBSCAN):** Se aplica el algoritmo de agrupamiento no supervisado HDBSCAN. Este logra encontrar "zonas densas" de alta concentración ciudadana (donde muchas personas hablan de lo mismo) mientras ignora sistemáticamente datos inconexos tratándolos como "ruido" estadístico (Tópico: `-1`), previniendo sesgos en la interpretación final.

### Fase C: Motor RAG (Retrieval-Augmented Generation) y Similitud de Coseno

El sistema ingresa a la biblioteca de documentos regulatorios de la CRA (Archivos PDF del Marco Tarifario y Estudios In-Extenso).

1. **Chunking Documental:** Librerías especializadas tronzan o tajan cada PDF en cientos de pequeños fragmentos ('Chunks') de 1000 caracteres, y a cada uno se le anota de cuál archivo y de qué página proviene.
2. **Mapeo:** Se vectorizan estos pedazos oficiales al mismo idioma espacial de los ciudadanos y se calcula la **Similitud del Coseno**. Se empareja cuál tema ciudadano es matemáticamente más idéntico a una sección regulatoria específica, descartando cualquier similitud menor al 30% (Score 0.3) para garantizar contundencia analítica libre de *alucinaciones*.

---

## 🖥️ 3. Manual de Usuario: Cómo ejecutar el Pipeline

El sistema está autocontenido en la carpeta matriz local:
`c:\Users\ccarvajalino\OneDrive - CRA\Aplicaciones\CRA-ControlSocial`

### 3.1 Actualizar datos (Back-End)

Si en el futuro el Excel original recibe 100,000 quejas nuevas o se publican nuevos PDFs, debes correr de nuevo el modelo analítico para recalcular el universo entero de quejas:

1. Abre tu **PowerShell** o Terminal.
2. Ingresa a la carpeta del proyecto y activa el entorno virtual de Python:

   ```powershell
   cd "c:\Users\ccarvajalino\OneDrive - CRA\Aplicaciones\CRA-ControlSocial"
   .\venv\Scripts\activate
   ```

3. Ejecuta el archivo principal:

   ```powershell
   python run_analysis.py
   ```

4. Minimiza la consola. Dependiendo la cantidad de observaciones nuevas, al procesador de tu computadora local le tomará entre **30 a 60 minutos** actualizar los algoritmos. El resultado reemplazará directamente tu archivo final `Analisis_Observaciones_Tarifas.xlsx`.

---

## 📊 4. Manual de Usuario: Interpretando el Dashboard Interactivo

Con el reporte en Excel listó, contarás con un visor sumamente potente ejecutado en la web para presentación a directivas, gerentes o para escaneos tácticos.

### 4.1. Iniciar la interfaz

En el mismo PowerShell (con el entorno activado), escribe el siguiente comando para levantar el servidor de visualización:

```powershell
streamlit run app.py
```

*(Si no abre tu navegador de manera nativa, simplemente copia la dirección **<http://localhost:8501>** en Chrome/Edge)*.

### 4.2. Gráficas Principales

1. **KPI Cards:** Indica el universo de procesamiento (Volumen base vs. Tópicos encontrados).
2. **Dashboard Bipartito (Barras y Semáforo de Criticidad):** Las quejas se dividen por "Actividades Verificadas". La Criticidad se segmenta en **Alta (Rojo)**, **Media (Naranja)** y **Baja (Verde)**. Un foco rojo alto advierte de muchísimos reclamos que están calcando o citando los PDFs originales del gobierno intensivamente.
3. **El Mapa Jerárquico Causal (Treemap):** El corazón analítico. Este inmenso lienzo de baldosas interactivas reemplaza los tradicionales y confusos "grafos de red".
   * **¿Qué es?** Muestra el impacto jerárquico. Las "cajas inmensas padres" son el Titular del PDF que concentra la ira/duda general.
   * **¿Cómo explorarlo?** Haciendo **clic en el documento** verás qué tópicos habitan dentro, y haciendo clic en el tópico específico verás un porcentaje de cuántas de las miles de quejas cayeron exactamente ahí. Presiona la banda gris superior de este gráfico para volver hacia arriba en la jerarquía.
4. **El Mapa Universal Iterativo (Distance Map):** Un plotter en 2D que muestra los círculos espaciales de los componentes extraídos. Sirve para corroborar semánticamente si dos círculos o temas son vecinos teóricos frente a la propuesta de la CRA.

---

## 📈 5. Manual de Usuario: Análisis Práctico con el Archivo de Trabajo (Excel)

Toda la "Inteligencia Ciega" de procesar las 51,000 filas se condensa en un archivo final súper enriquecido: **`Analisis_Observaciones_Tarifas.xlsx`**

Este libro debe ser tratado usando Filtros Básicos o Tablas Dinámicas.

**Diccionario Analítico de las columnas inyectadas por IA:**

* **`Nombre_Topic`:** Cuatro palabras clave que dictan de qué trató resumidamente el radicado (agrupado con miles iguales). Útil para las Agencias Jurídicas de la CRA que busquen redactar una sola *"respuesta general tipo"* agrupando a una matriz semántica de 5,000 quejosos, sin necesidad de leer carta por carta.
* **`Seccion_Resolucion_Mapeada`:** Espléndido filtro a la hora de identificar áreas de oportunidad técnica. Especifica exactamente "Dónde duele". Contiene el Nombre y la Página del PDF a la que va dirigida la queja. Las celdas marcadas `Sin mapeo directo` refieren a dudas aisladas o a ruido que no aplica para cambios normativos directos de resolución o estructura tarifaria in-extenso.
* **`Score_Similitud`:** (0.0 a 1.0). Indica pureza. Observaciones con Score del 99% (0.99) pueden delatar 'Copys-Pastes' idénticos inducidos por campañas políticas o de gremios, permitiendo clasificar de manera técnica el comportamiento de lobbies.

### Estrategia de Choque Ejecutivo (Top 10)

A través del archivo de apoyo adjunto **`generar_reporte_top10.py`** puedes correrlo cuando gustes y te generará un micro-archivo estadístico CSV que rankea las 10 páginas específicas exactas de todo tu cuerpo de PDFs que más quejas atrajeron en el radar volumétrico, constituyendo tu mapa de "puntos calientes" primario a atender por parte del marco tarifario regulatorio.
