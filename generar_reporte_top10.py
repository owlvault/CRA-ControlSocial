import pandas as pd

def generar_top_10():
    print("Cargando el archivo de análisis base...")
    try:
        df = pd.read_excel('Analisis_Observaciones_Tarifas.xlsx')
        
        # Filtramos unicamente aquellas que sí cruzaron con un PDF
        df_mapeadas = df[df['Seccion_Resolucion_Mapeada'] != 'Sin mapeo directo']
        
        # Agrupamos y contamos cuáles son las Páginas/Secciones que más recibieron observaciones
        top_10 = df_mapeadas['Seccion_Resolucion_Mapeada'].value_counts().head(10).reset_index()
        top_10.columns = ['Documento y Pagina PDF', 'Volumen_Quejas_Observaciones']
        
        # Opcional: Extraer ejemplos de qué fue lo que dijeron en esa sección más crítica (el tópico más frecuente)
        topico_frecuente = []
        for sec in top_10['Documento y Pagina PDF']:
            top_topic = df_mapeadas[df_mapeadas['Seccion_Resolucion_Mapeada'] == sec]['Nombre_Topic'].mode()[0]
            # Limpiamos el prefijo numérico del tópico
            top_topic_limpio = top_topic.split('_', 1)[-1] if '_' in top_topic else top_topic
            topico_frecuente.append(top_topic_limpio)
            
        top_10['Topico_Principal_Debatido'] = topico_frecuente
        
        # Exportar a CSV
        output_name = 'Top_10_Secciones_Criticas.csv'
        top_10.to_csv(output_name, index=False, encoding='utf-8-sig')
        
        print(f"\n¡Éxito! Archivo generado localmente: {output_name}")
        print("\n--- RESUMEN TOP 5 PÁGINAS MÁS CRÍTICAS ---")
        print(top_10.head(5).to_string(index=False))
        
    except Exception as e:
        print(f"Error al generar el reporte: {e}")

if __name__ == "__main__":
    generar_top_10()
