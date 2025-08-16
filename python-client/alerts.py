from query_metrics import query_prometheus

if __name__ == "__main__":
    cpu_query = '100 - (avg by(instance)(irate(node_cpu_seconds_total{mode="idle"}[1m])) * 100)'
    mem_query = '(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100'

    cpu_data = query_prometheus(cpu_query)
    mem_data = query_prometheus(mem_query)

    cpu_usage = float(cpu_data[0]['value'][1])
    mem_usage = float(mem_data[0]['value'][1])

    if cpu_usage > 80:
        print(f"⚠️ ALERTA: CPU alta ({cpu_usage:.2f}%)")
    if mem_usage > 90:
        print(f"⚠️ ALERTA: Memoria alta ({mem_usage:.2f}%)")
    if cpu_usage <= 80 and mem_usage <= 90:
        print("✅ Sistema en condiciones normales")
