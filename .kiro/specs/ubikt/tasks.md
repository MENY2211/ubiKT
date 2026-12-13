# Plan de implementación: UbiKT

- [x] 1. Preparar el proyecto
  - [x] 1.1 Estructura de carpetas, Git, entorno de Python con uv y `.gitignore` sin secretos ni datos
  - [x] 1.2 Proyecto de AWS en us-east-2 y límite de gasto
  - _Requisitos: 8.1_

- [x] 2. Datos públicos (M1)
  - [x] 2.1 Descargar DENUE 11/2026, Censo 2020 por AGEB, Marco Geoestadístico 2020, CONAPO 2020 y el tabulado de la EIC 2025
  - [x] 2.2 Validar uniones: 101 de 101 AGEB de Villahermosa con polígono, 98 con marginación, 97.6 % de los negocios en AGEB del Censo
  - [x] 2.3 Subir los archivos a S3 (`raw/`)
  - _Requisitos: 7.1, 7.4_

- [x] 3. ETL a hexágonos H3 (M2)
  - [x] 3.1 Población 2020 por AGEB y ajuste a 2025 con el total municipal (factor 1.031)
  - [x] 3.2 Reparto de la población por área con celdas H3 de resolución 10
  - [x] 3.3 Negocios por hexágono y catálogo de 610 giros
  - [x] 3.4 Salida en Parquet y ejecución local idéntica a la de la nube
  - [x] 3.5 Job de AWS Glue, Step Functions y EventBridge Scheduler semestral
  - _Requisitos: 7.2, 7.3_

- [x] 4. Análisis en Athena (M3)
  - [x] 4.1 Tablas externas sobre Parquet (`sql/01_crear_tablas.sql`)
  - [x] 4.2 Consulta de oportunidad y validación contra los cálculos locales
  - [x] 4.3 Puntuación con ajuste socioeconómico y normalización
  - [x] 4.4 Desiertos comerciales con umbral en la mediana de población
  - _Requisitos: 2.1, 2.2, 4.1_

- [x] 5. Asistente (M4)
  - [x] 5.1 Búsqueda por sinónimos y palabras clave sobre el catálogo real
  - [x] 5.2 Integración con Bedrock para elegir el giro y explicar zonas
  - [x] 5.3 Respaldo automático cuando Bedrock no está disponible
  - [ ] 5.4 Activar Bedrock en producción (pendiente de la aprobación de cuota de AWS)
  - _Requisitos: 1.1, 1.5, 3.2, 3.3_

- [x] 6. API (M5)
  - [x] 6.1 Rutas `/oportunidad`, `/giros` y `/salud` con Lambda y API Gateway
  - [x] 6.2 Caché en DynamoDB con versión y TTL
  - [x] 6.3 Ruta `/zona` con isócronas de Amazon Location Service y ficha de competidores
  - [x] 6.4 Población dentro del área por fracción de hexágono
  - [x] 6.5 Pruebas con pytest (9 pruebas)
  - _Requisitos: 1, 3, 5, 8.4_

- [x] 7. Frontend (M6)
  - [x] 7.1 Mapa con MapLibre y hexágonos con deck.gl
  - [x] 7.2 Componentes, paleta, íconos y autocompletado
  - [x] 7.3 Top 5, desiertos comerciales y ficha de competidores
  - [x] 7.4 Pantalla de bienvenida y enlaces para compartir resultados
  - [x] 7.5 Publicación en AWS Amplify desde GitHub
  - _Requisitos: 2.3, 2.4, 4.2, 5.3, 6_

- [x] 8. Operación y seguridad (M7)
  - [x] 8.1 Infraestructura como código con SAM
  - [x] 8.2 IAM con permisos mínimos, límite de solicitudes y CORS restringido
  - [x] 8.3 Panel de CloudWatch
  - _Requisitos: 8_

- [ ] 9. Entrega
  - [x] 9.1 README con arquitectura, fuentes, despliegue y limitaciones
  - [ ] 9.2 Video de máximo 5 minutos
  - [ ] 9.3 Registro de integrantes y envío por el canal oficial antes del 14/12/2026 23:59
