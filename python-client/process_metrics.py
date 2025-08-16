import requests
import matplotlib.pyplot as plt
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
import os
import datetime

PROMETHEUS_URL = "http://localhost:9090/api/v1/query"

# Crear carpeta de reportes
output_dir = os.path.join(os.path.dirname(__file__), "reports")
os.makedirs(output_dir, exist_ok=True)

# Ruta del PDF
pdf_filename = os.path.join(output_dir, f"process_system_metrics_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")

def query_prometheus(query):
    try:
        response = requests.get(PROMETHEUS_URL, params={'query': query})
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error consultando Prometheus para '{query}': {e}")
        return None

def get_process_metrics():
    queries = {
        "Procesos en ejecución": "node_procs_running",
        "Procesos bloqueados": "node_procs_blocked",
        "Procesos zombie": "node_procs_zombies"
    }
    results = {}
    for label, query in queries.items():
        data = query_prometheus(query)
        if data and 'data' in data and data['data']['result']:
            results[label] = float(data['data']['result'][0]['value'][1])
        else:
            results[label] = 0
    return results

def generate_process_graph(metrics):
    fig, ax = plt.subplots()
    ax.bar(metrics.keys(), metrics.values(), color=['#4CAF50', '#FFC107', '#F44336'])
    ax.set_title("Métricas de procesos del sistema")
    ax.set_ylabel("Cantidad")
    ax.set_xlabel("Tipo de proceso")
    plt.xticks(rotation=20)
    plt.tight_layout()

    buf = BytesIO()
    plt.savefig(buf, format='png')
    plt.close(fig)
    buf.seek(0)
    return buf

def generate_process_pdf_report():
    process_metrics = get_process_metrics()
    process_graph = generate_process_graph(process_metrics)

    doc = SimpleDocTemplate(pdf_filename, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Título
    elements.append(Paragraph("Reporte de métricas del sistema", styles["Title"]))
    elements.append(Spacer(1, 12))

    # Tabla de procesos
    table_data = [["Métrica", "Valor"]]
    for k, v in process_metrics.items():
        table_data.append([k, v])
    
    table = Table(table_data, colWidths=[200, 100])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.grey),
        ("TEXTCOLOR", (0,0), (-1,0), colors.whitesmoke),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0,0), (-1,0), 12),
        ("GRID", (0,0), (-1,-1), 1, colors.black)
    ]))
    elements.append(Paragraph("Métricas de procesos", styles["Heading2"]))
    elements.append(table)
    elements.append(Spacer(1, 20))

    # Imagen del gráfico
    elements.append(Paragraph("Gráfico de métricas de procesos", styles["Heading2"]))
    img = Image(process_graph, width=400, height=250)
    elements.append(img)

    # Guardar PDF
    doc.build(elements)
    print(f"Reporte generado: {pdf_filename}")
