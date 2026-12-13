# Guion del video de UbiKT (objetivo: 4:30, máximo 5:00)

> **Regla del reglamento:** si el video pasa de 5:00, el proyecto queda descalificado. Ensayen con cronómetro y apunten a 4:30.
> Graben la pantalla en 1080p con OBS. Antes de grabar, busquen "cafetería" y "papelería" una vez en la app para que ya estén en caché y respondan al instante.

| Tiempo | Qué se ve en pantalla | Qué se dice |
|---|---|---|
| **0:00 – 0:20** · Gancho | Página de inicio de https://ubikt.amplify.app | "Abrir un negocio es apostar los ahorros de una familia, y elegir mal la ubicación es una de las razones más comunes por las que un negocio cierra. Los datos para decidir mejor existen y son públicos, pero nadie los puede cruzar sin ser analista." |
| **0:20 – 0:40** · Qué es UbiKT | La promesa de la bienvenida | "UbiKT resuelve una sola pregunta de negocio: ¿dónde conviene abrir mi negocio en Villahermosa? Escribes qué quieres abrir y te dice en qué zona conviene, quién es tu competencia y por qué. Participamos en el reto de Inteligencia de Datos." |
| **0:40 – 1:20** · Demo: mapa | Escribir "quiero poner una cafetería" → Buscar. Mostrar el mapa y pasar el cursor sobre un hexágono | "Escribo como lo diría cualquier persona. UbiKT encuentra el giro oficial del INEGI y divide la ciudad en 119 zonas. Verde es oportunidad: mucha gente y poca competencia. Cada punto es una de las 342 cafeterías registradas." |
| **1:20 – 1:50** · Demo: desiertos | Recuadro ámbar de desiertos comerciales y bordes ámbar en el mapa | "Lo más valioso: los desiertos comerciales. Hay 17 zonas donde viven casi 69 mil personas y no hay ni una cafetería. En la principal viven 8,905 personas." |
| **1:50 – 2:30** · Demo: zona caminable | Clic en ese desierto → 10 min. Mostrar el área azul, la ficha de competidores y cambiar a 15 min | "Al elegir una zona, UbiKT calcula con Amazon Location Service hasta dónde llega un cliente caminando 10 minutos, cuánta gente vive ahí y quiénes son los competidores más cercanos, con nombre y colonia." |
| **2:30 – 2:45** · Compartir | Botón "Compartir" y abrir el enlace en otra pestaña | "Cada resultado tiene su propio enlace, para mandárselo a un socio o a quien te va a prestar para el local." |
| **2:45 – 3:45** · Arquitectura y AWS | Diagrama de arquitectura del README en GitHub. Luego, rápido: Step Functions en verde, tablas en Athena y el panel de CloudWatch | "Por dentro, todo vive en AWS. Los datos del INEGI y CONAPO llegan a S3. Un job de AWS Glue los limpia, ajusta la población a 2025 y la reparte en hexágonos. Step Functions orquesta el proceso y EventBridge Scheduler lo repite cada vez que el INEGI actualiza el directorio de negocios. Las consultas corren en Athena; la API es API Gateway con Lambda; DynamoDB guarda en caché cada resultado; Location Service calcula las rutas a pie, y Bedrock elige el giro y redacta las recomendaciones, con un respaldo para que la app nunca se caiga. El frontend se publica en Amplify y CloudWatch monitorea todo. Son 15 servicios definidos como código: se despliega con un solo comando y cuesta centavos al mes." |
| **3:45 – 4:00** · Kiro | Kiro abierto con `.kiro/specs/ubikt/requirements.md` y `tasks.md` | "Lo construimos con Kiro: definimos requisitos, diseño y tareas como specs, y el agente nos ayudó a implementarlos paso a paso." |
| **4:00 – 4:20** · Limitaciones y siguientes pasos | README, sección Limitaciones | "Somos honestos con sus límites: el Censo cuenta dónde vive la gente, no dónde trabaja, y el DENUE no registra todo el comercio informal. Los siguientes pasos: todo Tabasco y una capa de riesgo de inundación, clave en Villahermosa." |
| **4:20 – 4:35** · Cierre | Página de inicio con la URL visible | "Los datos ya eran públicos; solo las grandes cadenas podían pagar para interpretarlos. UbiKT le da esa misma inteligencia, gratis y en segundos, a cualquier emprendedor de Villahermosa. Somos perezancerof y angelaledev. Gracias." |

## Lista antes de grabar

- [ ] Cerrar pestañas y notificaciones; navegador en pantalla completa.
- [ ] No mostrar el número de cuenta de AWS, llaves ni el archivo `.env` (cuidado con la consola de AWS y la terminal).
- [ ] Precalentar la caché: buscar "cafetería" y "papelería" antes de grabar.
- [ ] Probar el audio del micrófono.
- [ ] Ensayar una vez completo con cronómetro.

## Después de grabar

- [ ] Duración final menor a 5:00 (revisar en el editor).
- [ ] Subir a YouTube como "No listado" (o al medio que pida la organización) y probar el enlace en una ventana privada.
- [ ] Poner el enlace en el README (`- **Video:**`).
