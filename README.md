Pipeline de ingeniería de datos que genera, transforma y carga datos bancarios sintéticos usando Apache Airflow, Docker y Google BigQuery, incluyendo el cálculo de un score de riesgo crediticio.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Airflow](https://img.shields.io/badge/Airflow-Docker-red)
![Docker](https://img.shields.io/badge/Docker-Compose-blue)
![BigQuery](https://img.shields.io/badge/GCP-BigQuery-orange)

## Descripción

Este proyecto implementa un pipeline ETL completo para un banco simulado. Genera datos sintéticos realistas (clientes, sucursales, transacciones) con Faker, calcula un score de riesgo crediticio ponderado a partir de factores de comportamiento del cliente, y carga los resultados en BigQuery. Todo orquestado con Apache Airflow corriendo en contenedores Docker.

## Arquitectura

Faker (datos sintéticos) Airflow DAG BigQuery (procesado)
holders, banks, --> extract --> 8 tablas: datos base
transactions transform (risk_score) --> + 5 tablas de negocio
(BigQuery crudo) load


## Stack tecnológico

| Herramienta | Uso |
|---|---|
| Apache Airflow | Orquestación del pipeline |
| Docker + Docker Compose | Contenerización del entorno |
| Google BigQuery | Almacenamiento de datos crudos y procesados |
| Python + Pandas | Transformación de datos y cálculo de risk_score |
| Faker | Generación de datos sintéticos realistas |
| PostgreSQL | Metadata de Airflow |

## Estructura del proyecto

bank-etl/
├── dags/
│ └── bank_etl_dag.py # DAG principal de Airflow
├── etl/
│ ├── generate_data.py # Generador de datos sintéticos con Faker
│ ├── extract.py # Extracción desde BigQuery
│ ├── transform.py # Cálculo de risk_score y tablas agregadas
│ └── load.py # Carga a BigQuery procesado
├── config/
│ └── settings.py # Configuración centralizada
├── docker-compose.yaml
├── Dockerfile
└── requirements.txt


## Diseño del risk_score

El score de riesgo se calcula normalizando cinco factores del cliente a una escala de 0 a 1 y ponderándolos según su importancia relativa en el comportamiento de pago:

| Factor | Peso |
|---|---|
| Mora actual (binario) | 35% |
| Mora histórica | 25% |
| Pagos atrasados | 20% |
| Monto solicitado | 12% |
| Balance en cuenta (relación inversa) | 8% |

El resultado se escala de 0 a 100. El balance se invierte en la fórmula porque un mayor balance representa menor riesgo.

## Datos generados

- 1000 clientes (holders)
- 10 bancos/sucursales
- Aproximadamente 200,000 transacciones (150 a 250 por cliente al año)

## Preguntas de negocio y tablas resultantes

| Tabla | Responde |
|---|---|
| risk_by_city | Qué ciudades tienen mayor riesgo promedio de morosidad |
| vip_customers | Qué clientes superan el umbral VIP de balance ($3,000,000) |
| top_transacting_customers | Qué clientes mueven más transacciones y monto |
| customers_by_city | Dónde están concentrados los clientes |
| payment_channel_usage | Qué canales de pago se usan más |

## Cómo correrlo localmente

### Requisitos previos
- Docker Desktop instalado
- Cuenta de Google Cloud con BigQuery habilitado
- Service Account con permisos de BigQuery Admin

### Pasos

1. Clonar el repositorio
```bash
git clone https://github.com/diegoFernandezB/bank-etl.git
cd bank-etl
```

2. Generar los datos sintéticos
```bash
pip install faker --break-system-packages
python etl/generate_data.py
```

3. Cargar los CSV generados como tablas en el dataset bank_analytics de BigQuery

4. Agregar credenciales de GCP como credentials.json en la raíz

5. Configurar variables de entorno en .env

GCP_PROJECT_ID=tu-proyecto-gcp
GOOGLE_APPLICATION_CREDENTIALS=/opt/airflow/credentials.json


6. Levantar los contenedores
```bash
docker compose up --build
```

7. Acceder a Airflow

http://localhost:8080
Usuario: admin
Contraseña: admin


8. Activar y disparar el DAG bank_etl_dag

## Dashboard en Power BI

9. Dashboard interactivo en Power BI que conecta directamente a BigQuery y visualiza:

- Total de clientes (1000) y clientes VIP (408, balance >= $3,000,000)
- Riesgo promedio de morosidad por ciudad
- Top 10 clientes por cantidad de transacciones
- Canales de pago mas utilizados

**Como usarlo:**
1. Abrir Power BI Desktop
2. Conectar a BigQuery, proyecto banking-etl, dataset bank_analytics_processed
3. Cargar las 8 tablas y configurar las relaciones entre holders, banks y transactions

## Próximos pasos
- Tests unitarios para la función de calculo de risk_score
- Alertas por Slack en caso de falla del pipeline

## Autor

Diego Fernández - Software Engineer
