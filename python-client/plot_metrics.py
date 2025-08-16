import requests
import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime, timedelta, UTC

PROMETHEUS_URL = "http://localhost:9090/api/v1/query_range"

def query_range(query, start, end, step):
    params = {
        'query': query,
        'start': start,
        'end': end,
        'step': step
    }
    response = requests.get(PROMETHEUS_URL, params=params)
    result = response.json()
    if result["status"] == "success":
        return result["data"]["result"]
    else:
        raise Exception("Error en consulta Prometheus")

def generate_plot_metrics_report():
    # Usar hora con zona horaria UTC
    end_time = datetime.now(UTC)
    start_time = end_time - timedelta(minutes=15)
    step = "15s"

    cpu_query = '100 - (avg by(instance)(irate(node_cpu_seconds_total{mode="idle"}[1m])) * 100)'
    data = query_range(cpu_query, start_time.timestamp(), end_time.timestamp(), step)

    if not data:
        print("No se obtuvieron métricas")
        print(f"Consulta: {cpu_query}")
        print(f"Desde: {start_time.isoformat()} Hasta: {end_time.isoformat()}")
        exit()

    timestamps = [datetime.fromtimestamp(float(ts), UTC) for ts, _ in data[0]['values']]
    values = [float(val) for _, val in data[0]['values']]
    df = pd.DataFrame({'Tiempo': timestamps, 'CPU %': values})

    # Crear carpeta para guardar reportes
    output_dir = os.path.join(os.path.dirname(__file__), "reports")
    os.makedirs(output_dir, exist_ok=True)

    # Nombre del archivo PDF con fecha
    filename = f"cpu_usage_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(output_dir, filename)

    # Graficar
    plt.figure(figsize=(10, 5))
    plt.plot(df['Tiempo'], df['CPU %'], marker='o', color='tab:red', label='CPU Usage %')
    plt.title('Uso de CPU - Últimos 15 minutos')
    plt.xlabel('Tiempo')
    plt.ylabel('CPU %')
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend()
    plt.tight_layout()

    # Guardar en PDF y mostrar
    plt.savefig(filepath, format='pdf')
    # plt.show()

    print(f"Gráfico guardado en: {filepath}")