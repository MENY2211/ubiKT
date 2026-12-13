# Requisitos: UbiKT

## Introducción

UbiKT ayuda a emprendedores de Villahermosa, Tabasco, a decidir dónde abrir un negocio. Cruza datos públicos del INEGI y CONAPO para responder una sola pregunta de negocio: **¿en qué zona de la ciudad conviene abrir un negocio de este giro?**

Reto del hackathon: Inteligencia de Datos. Alcance del MVP: ciudad de Villahermosa (localidad 0001, municipio 004 Centro, Tabasco).

## Requisitos

### Requisito 1: Búsqueda del giro en lenguaje natural

**Historia de usuario:** Como emprendedor, quiero escribir el negocio que quiero abrir con mis propias palabras, para no tener que conocer los códigos oficiales del INEGI.

#### Criterios de aceptación

1. CUANDO el usuario escriba un giro en texto libre ("papelería", "quiero poner una cafetería", "gym") EL SISTEMA DEBERÁ identificar el código SCIAN correspondiente entre los giros que existen en Villahermosa.
2. CUANDO el texto no corresponda a ningún giro EL SISTEMA DEBERÁ mostrar un mensaje que sugiera otras palabras.
3. CUANDO existan giros parecidos al elegido EL SISTEMA DEBERÁ ofrecerlos como alternativas ("¿Buscabas otra cosa?").
4. MIENTRAS el usuario escribe EL SISTEMA DEBERÁ sugerir giros para autocompletar.
5. SI Amazon Bedrock está disponible ENTONCES EL SISTEMA DEBERÁ usarlo para elegir el giro entre los candidatos; SI NO, DEBERÁ usar búsqueda por palabras clave y sinónimos sin interrumpir el servicio.

### Requisito 2: Mapa de oportunidad

**Historia de usuario:** Como emprendedor, quiero ver en un mapa qué zonas tienen más gente y menos competencia, para saber dónde empezar a buscar local.

#### Criterios de aceptación

1. CUANDO se identifique el giro EL SISTEMA DEBERÁ dividir la ciudad en hexágonos H3 de resolución 8 (~0.7 km²) y calcular para cada uno: población 2025, competidores del mismo giro y nivel de marginación.
2. EL SISTEMA DEBERÁ calcular la oportunidad como `población / (competidores + 1) × ajuste socioeconómico`, con un ajuste de 0.8 a 1.2 según el índice de marginación urbana de CONAPO, normalizada de 0 a 1.
3. EL SISTEMA DEBERÁ colorear cada hexágono según su oportunidad y mostrar a los competidores como puntos.
4. CUANDO el usuario pase el cursor sobre un hexágono EL SISTEMA DEBERÁ mostrar habitantes, competidores, marginación y oportunidad.

### Requisito 3: Las cinco mejores zonas

**Historia de usuario:** Como emprendedor, quiero una lista corta de las mejores zonas con una explicación, para entender por qué conviene cada una.

#### Criterios de aceptación

1. EL SISTEMA DEBERÁ mostrar las 5 zonas con mayor oportunidad, ordenadas de mayor a menor.
2. EL SISTEMA DEBERÁ acompañar cada zona con una explicación en español que use solo los datos calculados.
3. SI Amazon Bedrock no está disponible ENTONCES EL SISTEMA DEBERÁ generar la explicación con una plantilla.

### Requisito 4: Desiertos comerciales

**Historia de usuario:** Como emprendedor, quiero saber dónde vive mucha gente que no tiene ningún negocio de mi giro cerca, porque ahí hay demanda sin oferta.

#### Criterios de aceptación

1. EL SISTEMA DEBERÁ marcar como desierto comercial toda zona sin competidores del giro y con al menos tantos habitantes como la zona mediana de la ciudad.
2. EL SISTEMA DEBERÁ resaltar los desiertos en el mapa con un contorno distinto y resumir cuántos son y cuánta población suman.
3. CUANDO no existan desiertos EL SISTEMA DEBERÁ indicar que la ciudad ya está bien cubierta para ese giro.

### Requisito 5: Zona caminable y ficha de competidores

**Historia de usuario:** Como emprendedor, quiero saber a cuánta gente y a cuántos competidores llego caminando desde un punto, para evaluar un local concreto.

#### Criterios de aceptación

1. CUANDO el usuario elija una zona EL SISTEMA DEBERÁ calcular con Amazon Location Service el área a la que se llega caminando 5, 10 o 15 minutos.
2. EL SISTEMA DEBERÁ mostrar la población aproximada dentro del área y la lista de competidores con nombre y colonia.
3. EL SISTEMA DEBERÁ dibujar el área en el mapa y resaltar a los competidores que están dentro.
4. SI el punto está fuera de Villahermosa ENTONCES EL SISTEMA DEBERÁ rechazar la consulta con un mensaje claro.

### Requisito 6: Resultados compartibles

**Historia de usuario:** Como usuario, quiero compartir un resultado con un enlace, para que otra persona lo vea sin repetir la búsqueda.

#### Criterios de aceptación

1. CUANDO se muestre un resultado EL SISTEMA DEBERÁ reflejar el giro en la URL (`?giro=` o `?codigo=`).
2. CUANDO se abra una URL con esos parámetros EL SISTEMA DEBERÁ cargar el resultado automáticamente.
3. EL SISTEMA DEBERÁ ofrecer un botón para copiar el enlace.

### Requisito 7: Datos públicos actualizados

**Historia de usuario:** Como responsable del proyecto, quiero que los datos se procesen en la nube y se actualicen solos, para que la app no dependa de una computadora.

#### Criterios de aceptación

1. EL SISTEMA DEBERÁ usar solo datos públicos: DENUE 11/2026, Censo 2020 por AGEB, Encuesta Intercensal 2025, Marco Geoestadístico 2020 y el índice de marginación urbana 2020 de CONAPO.
2. EL SISTEMA DEBERÁ ajustar la población del Censo 2020 al total municipal de la Encuesta Intercensal 2025.
3. EL SISTEMA DEBERÁ procesar los datos con AWS Glue, orquestado por AWS Step Functions y programado con Amazon EventBridge Scheduler en junio y diciembre.
4. EL SISTEMA NO DEBERÁ almacenar ni exponer información personal.

### Requisito 8: Operación, seguridad y costo

**Historia de usuario:** Como responsable del proyecto, quiero que la app sea segura, barata y fácil de desplegar.

#### Criterios de aceptación

1. EL SISTEMA DEBERÁ desplegarse como infraestructura como código con un solo comando (`sam deploy`).
2. EL SISTEMA DEBERÁ usar un rol de IAM con permisos mínimos para cada componente.
3. EL SISTEMA DEBERÁ limitar la API a 10 solicitudes por segundo y aceptar llamadas del navegador solo desde el dominio de la app.
4. EL SISTEMA DEBERÁ guardar en caché los resultados por giro durante 7 días para responder al instante y reducir costos.
5. EL SISTEMA DEBERÁ publicar métricas de uso, tiempos y errores en un panel de Amazon CloudWatch.
