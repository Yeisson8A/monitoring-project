import requests
import matplotlib.pyplot as plt
from datetime import datetime, timedelta, timezone
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Image, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os

PROMETHEUS_URL = "http://localhost:3000/api/datasources/proxy/1/api/v1"
HEADERS = {"Authorization": "Bearer xxxxxxxxxxxxxxxxxxxxxxx"}

# Crear carpeta de reportes
output_dir = os.path.join(os.path.dirname(__file__), "reports")
os.makedirs(output_dir, exist_ok=True)

# Ruta del PDF
pdf_filename = os.path.join(output_dir, f"system_metrics_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")

def query_prometheus(query, start, end, step):
    url = f"{PROMETHEUS_URL}/query_range"
    params = {
        "query": query,
        "start": start.timestamp(),
        "end": end.timestamp(),
        "step": step
    }
    r = requests.get(url, headers=HEADERS, params=params)
    r.raise_for_status()
    data = r.json()["data"]["result"]
    return data

def get_disk_usage(start, end):
    query = "node_filesystem_size_bytes{fstype!=\"tmpfs\"} - node_filesystem_free_bytes{fstype!=\"tmpfs\"}"
    return query_prometheus(query, start, end, 60)

def get_system_load(start, end):
    query = "node_load1"
    return query_prometheus(query, start, end, 60)

def get_network_latency(start, end):
    query = "node_network_transmit_queue_length"
    return query_prometheus(query, start, end, 60)

def plot_metric(data, title, ylabel):
    plt.figure(figsize=(6, 4))
    for series in data:
        values = [float(v[1]) for v in series["values"]]
        timestamps = [datetime.fromtimestamp(v[0]) for v in series["values"]]
        plt.plot(timestamps, values, label=str(series["metric"]))
    plt.title(title)
    plt.xlabel("Tiempo")
    plt.ylabel(ylabel)
    plt.legend()
    plt.grid(True)
    buf = BytesIO()
    plt.savefig(buf, format="png")
    plt.close()
    buf.seek(0)
    return buf

def create_table(data, headers):
    table_data = [headers]
    for series in data:
        metric = str(series["metric"])
        last_value = float(series["values"][-1][1])
        table_data.append([metric, round(last_value, 2)])
    return table_data

def generate_system_pdf_report():
    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(minutes=30)

    disk_usage = get_disk_usage(start_time, end_time)
    system_load = get_system_load(start_time, end_time)
    network_latency = get_network_latency(start_time, end_time)

    doc = SimpleDocTemplate(pdf_filename, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    elements.append(Paragraph("System Metrics Report", styles["Title"]))
    elements.append(Spacer(1, 12))

    # Disk Usage
    elements.append(Paragraph("Uso de Disco", styles["Heading2"]))
    img_buf = plot_metric(disk_usage, "Uso de Disco", "Bytes Usados")
    elements.append(Image(img_buf, width=400, height=300))
    table_data = create_table(disk_usage, ["Dispositivo", "Uso (Bytes)"])
    table = Table(table_data)
    table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                               ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                               ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                               ("GRID", (0, 0), (-1, -1), 1, colors.black)]))
    elements.append(table)
    elements.append(Spacer(1, 12))

    # System Load
    elements.append(Paragraph("Carga del Sistema", styles["Heading2"]))
    img_buf = plot_metric(system_load, "Carga del Sistema", "Load Average")
    elements.append(Image(img_buf, width=400, height=300))
    table_data = create_table(system_load, ["Servidor", "Load"])
    table = Table(table_data)
    table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                               ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                               ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                               ("GRID", (0, 0), (-1, -1), 1, colors.black)]))
    elements.append(table)
    elements.append(Spacer(1, 12))

    # Network Latency
    elements.append(Paragraph("Latencia de Red", styles["Heading2"]))
    img_buf = plot_metric(network_latency, "Latencia de Red", "Queue Length")
    elements.append(Image(img_buf, width=400, height=300))
    table_data = create_table(network_latency, ["Interfaz", "Cola"])
    table = Table(table_data)
    table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                               ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                               ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                               ("GRID", (0, 0), (-1, -1), 1, colors.black)]))
    elements.append(table)

    doc.build(elements)
    print(f"Reporte PDF generado: {pdf_filename}")
