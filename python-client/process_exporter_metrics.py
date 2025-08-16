import requests
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import os
import datetime

PROMETHEUS_URL = "http://localhost:9090/api/v1/query"
QUERY = 'process_resident_memory_bytes'  # Métrica del process_exporter

# Crear carpeta de reportes
output_dir = os.path.join(os.path.dirname(__file__), "reports")
os.makedirs(output_dir, exist_ok=True)

# Ruta del PDF
pdf_filename = os.path.join(output_dir, f"process_exporter_metrics_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")

def get_process_list():
    response = requests.get(PROMETHEUS_URL, params={"query": QUERY})
    data = response.json()

    processes = []
    for result in data.get('data', {}).get('result', []):
        proc_name = result['metric'].get('instance', 'unknown')
        mem_bytes = float(result['value'][1])
        processes.append((proc_name, mem_bytes / 1024 / 1024))  # MB

    return sorted(processes, key=lambda x: x[1], reverse=True)

def save_to_pdf(df, pdf_path):
    with PdfPages(pdf_path) as pdf:
        # Página 1: Tabla de procesos
        fig, ax = plt.subplots(figsize=(8, len(df) * 0.3 + 1))
        ax.axis('off')
        table_data = [["Proceso", "Memoria (MB)"]] + df.values.tolist()
        table = ax.table(cellText=table_data, loc='center', cellLoc='center')
        table.auto_set_font_size(False)
        table.set_fontsize(8)
        table.scale(1, 1.2)
        ax.set_title("Listado de procesos", fontsize=14, pad=20)
        pdf.savefig(fig, bbox_inches='tight')
        plt.close(fig)

        # Página 2: Top 10 procesos por memoria
        fig, ax = plt.subplots(figsize=(8, 5))
        top_df = df.head(10)
        ax.barh(top_df["Proceso"], top_df["Memoria (MB)"], color='skyblue')
        ax.set_xlabel("Memoria (MB)")
        ax.set_ylabel("Proceso")
        ax.set_title("Top 10 procesos por uso de memoria")
        ax.invert_yaxis()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close(fig)

    print(f"Reporte PDF generado: {pdf_path}")

def generate_report_process():
    process_list = get_process_list()

    # Crear DataFrame
    df = pd.DataFrame(process_list, columns=["Proceso", "Memoria (MB)"])

    # Guardar PDF con tabla y gráfico
    save_to_pdf(df, pdf_filename)
