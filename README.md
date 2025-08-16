# Monitoring Project: Grafana + Prometheus + Node Exporter + Python Client

## Requisitos
- Docker y Docker Compose
- Python 3.8+

## Levantar Prometheus, Grafana y Node Exporter
```
cd monitoring-project
docker-compose up -d
```

## Acceder a los servicios
- Grafana → http://localhost:3000
- Prometheus → http://localhost:9090
- Node Exporter → http://localhost:9100/metrics
- Process Exporter → http://localhost:9256/metrics

## Configurar Grafana
- Agregar Data Source: Prometheus → URL: http://prometheus:9090
- Importar Dashboard ID 1860

## Ejecutar el cliente Python
```
cd python-client
pip install -r requirements.txt
python main.py
```

## Service Account Token
- En la consola de Grafana dar click en `Administration` en el panel izquierdo, `Users and access`, y seleccionar `Service Accounts`
- Se debe crear un Service Account en caso de no tenerlo, indicando nombre y rol (Viewer)
- Luego se debe dar click en `Add Service Account Token` y `Generate Token`