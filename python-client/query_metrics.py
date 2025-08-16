from datetime import datetime
import matplotlib.pyplot as plt
import os
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd
import requests

PROMETHEUS_URL = "http://localhost:9090/api/v1/query"

def query_prometheus(query):
    response = requests.get(PROMETHEUS_URL, params={'query': query})
    result = response.json()
    if result["status"] == "success":
        return result["data"]["result"]
    else:
        raise Exception(f"Error en consulta Prometheus: {result}")

def fetch_metrics():
    metrics = {}

    # Uso CPU (%)
    cpu_query = '100 - (avg by(instance)(irate(node_cpu_seconds_total{mode="idle"}[1m])) * 100)'
    cpu_data = query_prometheus(cpu_query)
    metrics['CPU %'] = float(cpu_data[0]['value'][1]) if cpu_data else None

    # Uso Memoria (%)
    mem_query = '(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100'
    mem_data = query_prometheus(mem_query)
    metrics['Memoria %'] = float(mem_data[0]['value'][1]) if mem_data else None

    # Uso Disco raíz (%)
    disk_query = '(1 - (node_filesystem_free_bytes{mountpoint="/"} / node_filesystem_size_bytes{mountpoint="/"})) * 100'
    disk_data = query_prometheus(disk_query)
    metrics['Disco raíz %'] = float(disk_data[0]['value'][1]) if disk_data else None

    # Tráfico de red recibido (MB/s)
    net_in_query = 'sum(rate(node_network_receive_bytes_total[1m])) / 1024 / 1024'
    net_in_data = query_prometheus(net_in_query)
    metrics['Red In (MB/s)'] = float(net_in_data[0]['value'][1]) if net_in_data else None

    # Tráfico de red enviado (MB/s)
    net_out_query = 'sum(rate(node_network_transmit_bytes_total[1m])) / 1024 / 1024'
    net_out_data = query_prometheus(net_out_query)
    metrics['Red Out (MB/s)'] = float(net_out_data[0]['value'][1]) if net_out_data else None

    return metrics

def generate_query_metrics_report():
    # Obtener métricas
    data = fetch_metrics()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    df = pd.DataFrame([data], index=[timestamp])

    # Mostrar en consola
    print("\nMétricas actuales del sistema:\n")
    print(df.to_markdown())

    # Crear carpeta de reportes
    output_dir = os.path.join(os.path.dirname(__file__), "reports")
    os.makedirs(output_dir, exist_ok=True)

    # Ruta del PDF
    pdf_filename = os.path.join(output_dir, f"metrics_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")

    with PdfPages(pdf_filename) as pdf:
        # Gráfico de tabla en PDF
        fig_table, ax_table = plt.subplots(figsize=(8, 2))
        ax_table.axis('tight')
        ax_table.axis('off')
        table_data = [df.columns.tolist()] + df.values.tolist()
        ax_table.table(cellText=table_data, loc='center')
        ax_table.set_title(f"Reporte de métricas - {timestamp}")
        pdf.savefig(fig_table)
        plt.close(fig_table)

        # Gráfico de barras en PDF
        fig_bar, ax_bar = plt.subplots(figsize=(8, 5))
        ax_bar.bar(df.columns, df.iloc[0].fillna(0), color=['tab:red', 'tab:blue', 'tab:green', 'tab:orange', 'tab:purple'])
        ax_bar.set_title("Métricas del sistema (Actuales)")
        ax_bar.set_ylabel("Valor")
        ax_bar.grid(axis='y', linestyle='--', alpha=0.6)
        plt.xticks(rotation=45, ha='right')
        pdf.savefig(fig_bar)
        plt.close(fig_bar)

    print(f"Reporte guardado en: {pdf_filename}")