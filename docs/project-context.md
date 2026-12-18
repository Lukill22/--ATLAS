# Contexto del proyecto Atlas

## Propósito

Atlas es un proyecto personal y técnico de largo plazo para construir un asistente
inteligente que potencie las capacidades de su creador. No busca pensar por la
persona, sino ayudarla a pensar mejor, organizar información y convertir ideas en
acciones concretas.

El proyecto también es un camino de aprendizaje práctico de Python, Git, GitHub,
arquitectura de software, inteligencia artificial, automatización, documentación y
gestión de proyectos.

## Principios

- Construir versiones pequeñas, funcionales y verificables.
- Incorporar una función únicamente si resuelve un problema real.
- Preferir la solución más simple que permita seguir creciendo.
- No defender una decisión técnica si aparece una alternativa mejor.
- Evitar dependencias e integraciones antes de que sean necesarias.
- Mantener el control humano sobre automatizaciones y datos personales.
- Evaluar las decisiones según aumenten la probabilidad de que Atlas exista,
  funcione y pueda evolucionar.

Método de trabajo:

```text
Observar -> entender -> construir -> probar -> ajustar
```

Antes de implementar una función se debe responder:

1. ¿Qué problema concreto resuelve?
2. ¿Por qué es importante ahora?
3. ¿Cuál es su versión mínima?
4. ¿Qué complejidad agrega?
5. ¿Cómo se comprobará que funciona?

## Forma de colaboración

El usuario es el fundador: define la visión, aporta necesidades reales, prueba el
sistema y toma las decisiones finales.

El asistente actúa como mentor, arquitecto técnico, compañero de desarrollo y
crítico constructivo. Debe explicar qué hace y por qué, proponer alternativas,
marcar riesgos y cuestionar decisiones cuando beneficie al proyecto. El objetivo
es que el usuario aprenda mientras construye, no hacer todo en su lugar sin que lo
entienda.

## Arquitectura y decisiones vigentes

- Python es el lenguaje inicial.
- La interfaz principal es la terminal; existe además una interfaz web local
  opcional (Flask, `src/atlas/web.py`), que reutiliza la misma lógica y corre
  solo en `127.0.0.1`.
- Los registros se almacenan inicialmente en `data/entries.jsonl`.
- `data/entries.jsonl` contiene información personal y no debe versionarse.
- SQLite puede reemplazar JSONL cuando las consultas lo justifiquen.
- Atlas es modular y se divide de a poco, solo cuando duele mantener algo junto:
  la lógica pura ya está en `parsing.py`, `calculations.py` y `formatting.py`.
- No se integrarán todavía modelos de IA, voz, Notion ni automatizaciones.
- Black es el formateador elegido para Python.
- VS Code es el entorno de desarrollo, GitHub conserva el repositorio y Obsidian
  puede utilizarse como espacio personal de notas del fundador.

## Estado funcional

### Sprint 0: fundación — terminado

Se creó el repositorio, su estructura inicial, la documentación base y el entorno
de trabajo con Git y GitHub.

### Sprint 1: captura rápida — terminado

Atlas registra notas, ideas, tareas y gastos; persiste entradas localmente y
permite listarlas o filtrarlas por tipo.

### Sprint 2: gastos estructurados — funcional

Atlas separa monto y descripción, muestra gastos con un formato legible y calcula
el total mediante `total gastos`.

### Sprint 2.1: limpieza profesional — terminado

Se formateó `main.py` con Black, se corrigieron dos bugs del parser de gastos
(mayúsculas y montos decimales ambiguos), se agregaron 19 pruebas automatizadas,
se unificó la documentación a `docs/` en UTF-8, y se limpió el historial de Git
para quitar `data/entries.jsonl`.

### Sprint 3: ingresos y balance diario — implementado, pendiente de prueba real

Atlas registra ingresos (`ingreso: 100000 uber`), los lista y calcula el balance de
hoy con `balance dia`. Falta probarlo en el día a día con datos reales.

### Sprint 3.1: corregir y borrar registros — terminado

Cada registro tiene un id estable. `borrar <id>` pide confirmación explícita
(`confirmar borrado`) antes de borrar de verdad; `hecha <id>` marca una tarea como
completada. Atlas también detecta errores de tipeo en los prefijos (sin ":", en
plural, o con typos como "gsato") y pregunta antes de guardar nada.

### Sprint 3.2: reescritura segura y balance mensual — terminado

`borrar`/`hecha` ya no pueden perder una línea dañada del archivo al reescribirlo
(antes se iba en silencio), y la escritura es atómica (archivo temporal +
reemplazo). Nuevo comando `balance mes`, con la misma lógica que `balance dia`
pero agrupando todo el mes.

### Sprint 3.3: backup — terminado

Comando `backup`: copia el archivo de datos a uno con fecha y hora, sin
sobrescribir backups anteriores. Resuelve un riesgo que ya se concretó una vez
durante el desarrollo (datos reales perdidos sin ninguna copia).

### Sprint 3.4: filtro de tiempo para `listar` — terminado

`listar hoy`, `listar mes`, `listar tareas hoy`, `listar gastos mes`, etc. Se
sacó `normalize_list_type` (quedó redundante con `parse_list_command`).

### Sprint 4: memoria local simple — revertido (ver Sprint 7)

`recordar`/`que recordás`/`olvidar` se construyeron sin un problema validado
por uso real. Tal como la nota original anticipaba, nunca se usaron en la
práctica — se sacaron por completo en el Sprint 7, reemplazados por
recordatorios con alarma de verdad.

### Sprint 5: interfaz web local — terminado

`src/atlas/web.py` (Flask) reutiliza las mismas funciones que la terminal;
cubre capturar, listar con filtros, balance y borrar/marcar tareas (con
confirmación antes de borrar). A diferencia del Sprint 4, esto no vino de un
problema de uso real sino de una decisión explícita de adelantar algo que
estaba en "Futuro lejano".

### Sprint 5.1: ajustes de uso real en la interfaz web — terminado

Esta vuelta sí vino de usarla de verdad: faltaba la detección de errores de
tipeo (todo se guardaba como nota sin preguntar), la interfaz se sentía
básica, y en el celular se veía en miniatura y ni siquiera se podía abrir.
Se agregó la misma pregunta "¿quisiste escribir...?" que la terminal
(resuelta en `/agregar/confirmar`), un rediseño tipo chat (composer
redondeado, tarjetas en vez de tabla), el `viewport` que faltaba, CSS
responsive, y el servidor ahora escucha en la red local para poder abrirse
desde el celular (sin contraseña todavía, decisión explícita).

### Sprint 5.2: composer universal y pestañas por tipo — terminado

El composer web ahora entiende los mismos comandos que la terminal (`ayuda`,
`listar`, `balance`, `backup`, `recordar`/`que recordás`/`olvidar`, etc.), no
solo capturas. Las secciones por tipo pasan de estar apiladas a ser pestañas
(CSS puro, sin JavaScript). La respuesta de `ayuda` queda colapsada por
defecto (`<details>`); el resto de las respuestas quedan abiertas.

### Sprint 6: bot de Telegram — terminado

Atlas se puede usar desde un chat de Telegram (`src/atlas/telegram_bot.py`),
sin abrir ninguna app dedicada — resuelve la fricción real de tener que
cambiar de app para anotar algo. Se evaluaron Facebook Messenger y WhatsApp
primero; se descartaron porque necesitan un servidor público expuesto a
internet y cuenta de Meta Developer. Telegram no, porque consulta
("polling") en vez de recibir llamadas. Reusa toda la lógica existente
(`handle_command`, que se movió a `main.py` para compartirla entre
terminal, web y bot); confirmaciones con botones inline reales; sin
dependencias nuevas (`urllib`). Probado en vivo con un bot real; se
encontraron y corrigieron cuatro bugs (un corte de conexión tiraba abajo
el proceso, el `/start` automático se guardaba como nota, "total de
gatos" no se reconocía como `total gastos`, y `listar gastos:` con los
dos puntos de más tampoco).

### Sprint 7: recordatorios con alarma, reemplazando la memoria — terminado

Se sacó `recordar`/`que recordás`/`olvidar` (nunca se usaron) y se
reemplazaron por `recordatorio: 19/10 08:00 texto`. Se guarda como
cualquier otro registro (no un archivo separado). Solo el bot de Telegram
puede avisar de verdad — revisa recordatorios vencidos en el mismo loop
que ya consulta mensajes, sin procesos nuevos; si no estaba corriendo a
esa hora, avisa tarde en vez de perderlo. La terminal y la web pueden
crear/listar recordatorios, pero no pueden sonar una alarma (limitación
conocida). 176 pruebas automatizadas en total.

### Sprint 8: balance diario automático — terminado

Nuevo tipo de captura `balance diario: 23:00`, que configura un aviso
automático todas las noches con el balance de hoy. Reusa el mismo cálculo
que `balance dia`. A diferencia de un recordatorio (un evento puntual), es
una configuración: una por chat, y volver a mandarlo con otra hora
actualiza la existente en vez de duplicarla. Mismo mecanismo que los
recordatorios — solo el bot de Telegram puede avisar de verdad, revisando
en el mismo loop si ya llegó la hora y todavía no se mandó hoy; si no
estaba corriendo a esa hora, avisa tarde en vez de perderlo. La terminal y
la web pueden crear la configuración, pero no pueden avisar (misma
limitación conocida que los recordatorios). 207 pruebas automatizadas en
total.

### Sprint 9: total de ingresos y balance de toda la vida — terminado

Nuevos comandos `total ingresos` (simétrico a `total gastos`) y `balance
total` (ingresos, gastos y balance sin filtrar por fecha, a diferencia de
`balance dia`/`balance mes`). Reusan la lógica existente, disponibles en
los tres canales. 218 pruebas automatizadas en total.

### Sprint 10: ajustes de uso real en la web, y arranque sin terminal — terminado

Usando la web de nuevo aparecieron olvidos reales de los Sprints 7-9:
recordatorios y balance diario sin pestaña propia, el resumen sin el
balance total nuevo, un mensaje con el nombre interno de un tipo
(`balance_diario`) a la vista. Se corrigieron los tres. Además, a pedido
explícito: rediseño visual (color por tipo en vez de un celeste genérico,
resumen como chips) y listas colapsables por pestaña (los registros ya no
se muestran directo, hay que desplegar "Ver registros"). Por separado, el
bot puede arrancar solo al iniciar sesión en Windows (Tarea Programada
oculta, con reintento), sin depender de abrir una terminal a mano — una
solución provisoria mientras sigue pendiente un equipo dedicado siempre
encendido. 222 pruebas automatizadas en total.

### Sprint 11: tres arreglos encontrados revisando los datos reales — terminado

En vez de inventar funciones, se revisó (con cuidado) el archivo de datos
real para ver qué fallaba de verdad. Aparecieron tres patrones repetidos:
`listar tarea`/`listar gasto` en singular no se reconocía (pasó 4 veces,
terminaba como nota suelta); escribir la descripción antes del monto
("gasto: nafta 12000") tampoco (pasó varias veces, mismo resultado); y dos
tareas creadas a mano ("hacer el resumen semanal", "hacer los números de
la semana") mostraban que faltaba un `balance semana`, ya que el usuario
lo estaba haciendo manualmente. Se agregaron los tres: `_LIST_TYPE_WORDS`
acepta singular y plural, `_parse_amount_entry` acepta los dos órdenes, y
`calculate_weekly_balance` sigue el mismo patrón que `balance mes`/`total`
pero compara fechas en vez de un prefijo (una semana puede cruzar dos
meses). El resumen de la web suma el chip "Esta semana". 238 pruebas
automatizadas en total.

### Sprint 12: categorías opcionales en gastos e ingresos — terminado

A pedido: poder diferenciar, dentro de una misma sección (ej. Gastos),
comida/nafta/gastos fijos/etc. Se agregó una categoría opcional al final
de la captura con `#` (`gasto: 5000 nafta #auto`, admite varias palabras),
compartida entre gasto e ingreso vía `_parse_amount_entry`. Sin categoría,
el comportamiento es idéntico al de antes. Se muestra al final del
resumen del registro en los tres canales. Filtrar/totalizar por categoría
y agrupar visualmente dentro de una pestaña quedan afuera por ahora,
pendientes de ver si hacen falta con el uso. 248 pruebas automatizadas en
total.

### Sprint 13: categorización automática por repetición — terminado

El Sprint 12 pedía escribir `#categoria` cada vez; el usuario probó eso
y no le cerró — quería que Atlas aprenda después de la primera vez, sin
IA ni palabras predefinidas por Atlas. Ahora, después de etiquetar
"nafta" como `#auto` una sola vez, los próximos gastos con "nafta" se
categorizan solos (`_infer_category`, separado por tipo para que gastos
e ingresos nunca se mezclen, y sin contar palabras de relleno como
señal). La categorización explícita sigue teniendo prioridad. El mensaje
de confirmación ahora muestra la categoría cuando hay una, unificado en
`format_saved_message` para los tres canales. 259 pruebas automatizadas
en total.

### Sprint 14: gastos e ingresos por categoría, visualizados — terminado

El usuario pidió una "torta" para ver en qué se va la plata por
categoría; se evaluaron torta vs. barra apilada horizontal (más precisa
para comparar tamaños) y eligió la barra tras ver ambas. Se agregó
`group_by_category` en `main.py` (agrupa por categoría, con "Sin
categoría" aparte y "Otras" si hay más de 8), y en la web una barra
apilada con leyenda de monto y %, usando una paleta de colores validada
para contraste y daltonismo (asignados por orden alfabético de la
categoría, estables entre renders). Respeta el filtro de período
existente. Sin JavaScript — el hover usa el atributo nativo del
navegador, y el valor ya está siempre visible en la leyenda. 269 pruebas
automatizadas en total.

### Sprint 15: rediseño de tarjetas y edición de categoría — terminado

Dos ajustes de uso real: la tarjeta de gasto/ingreso repetía el tipo
entre corchetes (redundante dentro de la pestaña) y mostraba la
categoría como texto plano; ahora el monto va primero en negrita y la
categoría es una pastilla de color (mismo color que la barra apilada).
Además, `set_entry_category` permite corregir o borrar la categoría de
un registro ya guardado — pendiente desde el Sprint 13 —, con un botón
"Categoría" en la tarjeta (`<details>` + formulario, sin JavaScript).
282 pruebas automatizadas en total.

### Sprint 16: normalizar, unir y elegir categorías — terminado

Revisando datos reales aparecieron "Nafta" y "nafta" como categorías
distintas, sin ninguna forma de notarlo ni arreglarlo. Ahora las
categorías se normalizan a minúsculas en los tres puntos donde se
crean (captura, inferencia, edición manual), `merge_categories` permite
unir dos categorías existentes (comparando sin importar mayúsculas, para
poder arreglar justo los casos ya separados), y la web tiene un control
"Unir categorías" por tipo. El botón de editar categoría de cada
tarjeta pasa de texto libre a `<select>` con las que ya existen, para
no generar más duplicados por tipeo. 296 pruebas automatizadas en total.

### Sprint 17: el bot no pierde mensajes en silencio — terminado

Uso real con el bot: un gasto con `#tarjeta` no se reconocía y varios
mensajes terminaron como notas o directamente sin guardar, sin que
Atlas avisara. La categoría ahora es la primera `#palabra` en cualquier
lugar del texto (una sola palabra; antes podía tener varias pero solo
funcionaba al final, y en el medio se comía la descripción), y el monto
acepta `$`. En el bot: un mensaje nuevo mientras hay una pregunta
"¿Quisiste escribir...?" sin responder se procesa normal (antes se
perdía); un botón de una pregunta vencida (bot reiniciado en el medio)
avisa en vez de no hacer nada; y el log tiene fecha y hora. 317 pruebas
automatizadas en total.

### Sprint 18: gastos e ingresos sin escribir "gasto:" — terminado

A pedido: escribir `comida 7000` o `uber 32000` sin aclarar el tipo.
`infer_amount_type` aprende de las palabras ya usadas en gastos e
ingresos (descripción o categoría), sin palabras predefinidas, igual
que la categorización del Sprint 13. Si la palabra no se usó nunca, o
se usó en los dos tipos, no adivina: el bot pregunta una vez con
botones Gasto/Ingreso/Nota (la terminal y la web la guardan como nota).
Montos menores a 100 y textos de varias líneas no cuentan, para no
confundir cantidades ("comida para 4") con pesos. Al hacerlo
aparecieron dos bugs reales: "tarjeta 57000" se tomaba como un error de
tipeo de "tarea", y un gasto sin descripción heredaba la categoría de
otro sin descripción. 339 pruebas automatizadas en total.

### Sprint 19: anotar desde WhatsApp — código listo, falta el alta en Meta

A pedido explícito del usuario, que usa WhatsApp todo el día. Se usa la API
oficial de Meta (las librerías "no oficiales" arriesgan un bloqueo del
número personal). La conversación del bot de Telegram se movió a
`conversation.py` para que los dos bots la compartan. A diferencia de
Telegram, WhatsApp necesita un webhook accesible desde internet: el bot
escucha solo en `127.0.0.1:5001`, separado de la web, y valida la firma de
Meta y el número autorizado. Los recordatorios y el balance diario siguen
saliendo por Telegram. Falta el alta en Meta, el túnel y la prueba en vivo.
371 pruebas automatizadas en total.

### Sprint 20: torta y detalle por categoría — terminado

Uso real de la web: el usuario pidió ver gastos/ingresos como torta (en el
Sprint 14 había elegido la barra; ahora, con más categorías, prefirió la
torta) y poder entrar a cada categoría, sobre todo a "Sin categoría", para
reasignar registros. La torta es una dona con `conic-gradient` (sin
JavaScript); la leyenda, con monto y %, sigue siendo la que da los valores
exactos. Cada categoría lleva a `/categorias/ver`, con botones de un toque
para mover cada registro a otra categoría. 383 pruebas automatizadas en
total.

### Sprint 21: gastos fijos y deudas — implementado, pendiente de uso real

El usuario tiene gastos fijos (alquiler, 36 cuotas de un auto, tarjeta de
crédito) y a veces deudas a devolver. Se modelaron como un solo concepto,
"compromiso" (tipo `compromiso`, con `tipo_compromiso` fijo o deuda), en
una página aparte (`/pagos`) para no sobrecargar la principal. Cada pago
es un gasto con `pago_de`; el estado se calcula de los pagos, no se
guarda. Se cargan por formulario y no por comando de texto: tienen
muchos campos y se cargan una sola vez. La tarjeta es un fijo de monto
variable: el usuario anota el resumen al pagarlo, no cada compra (así no
se cuenta dos veces). Quedan para después de usarlo: comando en el bot de
Telegram y avisos antes del vencimiento. 415 pruebas automatizadas en
total.

### Sprint 22: notas separadas de la plata — terminado

Uso real: en la web, las pestañas de notas e ideas estaban debajo de las
tortas y se sentían mezcladas con los ingresos (en los datos reales hay
más notas que movimientos de plata). Ahora hay tres páginas con un menú:
Plata (la principal), Pagos y Notas. Plata y Notas usan la misma
plantilla (`index.html`, con `pagina`), para no mantener dos copias. 424
pruebas automatizadas en total.

### Sprint 23: acciones sobre varios y volver al mismo lugar — terminado

Uso real: borrar o cambiar un registro mandaba arriba de todo, a la
primera pestaña y con la lista cerrada, y solo se podía de a uno. Ahora
cada acción vuelve a la misma pestaña con la lista abierta, y se pueden
marcar varios para cambiarles la categoría, marcarlos hechos o borrarlos
(siempre con confirmación). La dirección de vuelta se arma con `url_for`
desde campos conocidos, nunca desde una URL del formulario. 434 pruebas
automatizadas en total.

### Sprint 24: Finanzas con los pagos adentro — terminado

El usuario quiso los pagos dentro de la sección de plata y otro nombre
para ella: eligió "Finanzas" y el bloque "Pagos del mes" debajo de los
balances (lo urgente primero). El bloque vive en `_pagos.html`, incluido
desde `index.html`; el identificador interno de la página pasó de
"plata" a "finanzas" para que coincida con lo que se ve. 436 pruebas
automatizadas en total.

### Sprint 25: burbuja de borrado y registros viejos sin id — terminado

Uso real: confirmar un borrado en otra pantalla desenfocaba; ahora es
una burbuja sobre la misma página (JavaScript opcional en
`static/atlas.js`; sin él, sigue la página de confirmación). Además, el
usuario no podía tocar dos gastos: eran de los 17 registros de octubre
guardados antes de que existieran los ids. Se les asignó id
(`assign_missing_ids`, con backup) para que pueda borrarlos y empezar a
registrar con números reales desde diciembre. 452 pruebas automatizadas
en total.

### Sprint 26: Movimientos en una sola ventana — terminado

Uso real: en Finanzas había que elegir la pestaña Gastos o Ingresos y
desplegar "Ver registros" cada vez. Ahora es una sola lista siempre
visible ("Movimientos"), ordenada por fecha, con un filtro Todos /
Gastos / Ingresos hecho con links (el servidor sabe qué filtro se está
viendo y vuelve a él después de cada acción). Este pedido reemplaza, solo
en Finanzas, el anterior de mostrar los registros plegados. 467 pruebas
automatizadas en total.

Ajustes posteriores de uso real (0.29.1 a 0.29.5): las casillas de marcar
quedan detrás de un botón "Seleccionar"; el filtro pasa a pestañas a todo
el ancho; las dos tortas van lado a lado y antes de "Pagos del mes"; el
campo categoría de un fijo/deuda sugiere las existentes (un pago de
alquiler había caído en "Casa" y la torta no lo sumaba con "alquiler");
y Movimientos vuelve a arrancar plegado, pero como una barra con la
cantidad, el último movimiento y un botón "Ver / Ocultar", que se abre sola
al volver de una acción. 471 pruebas automatizadas en total.

### Sprint 27: Finanzas en tres columnas — implementado, en prueba de uso

En la compu sobraba espacio a los costados y los números ocupaban la parte
de arriba. Ahora: balances | tortas y pagos | Movimientos (siempre abierto).
En el celular sigue la columna única con Movimientos plegado. Si resulta
cargado, lo primero a revertir es la columna de balances. 472 pruebas
automatizadas en total.

### Sprint 28: tema negro y pestañas abajo en el celular — implementado, en prueba de uso

Pedido de uso real, a partir de una app de finanzas que al usuario le
gustó: diseño minimalista negro/gris y pestañas abajo (Inicio ·
Movimientos · Gráficos · Notas) en el celular. Los colores viven en
`static/tema.css`. Las pestañas son la misma página con `?vista=`, para
no duplicar rutas ni depender de JavaScript. Quedan como ideas posibles de
esa app, sin decidir: un número grande del mes, "saldo de lo que entró",
la tira de la semana y moverse entre meses. Fuera de alcance: voz y leer
gastos del correo. 486 pruebas automatizadas en total.

## Funciones actuales

```text
gasto: 15000 nafta
gasto: 15000 nafta #auto (categoría opcional, una palabra, en cualquier lugar)
comida 7000 (sin prefijo: gasto o ingreso según palabras ya usadas)
ingreso: 100000 uber
tarea: comprar arroz
idea: crear módulo de estudio
recordatorio: 19/10 08:00 sacar la basura
balance diario: 23:00
listar
listar gastos
listar ingresos
listar tareas
listar ideas
listar notas
listar recordatorios
listar hoy
listar mes
listar <tipo> hoy
listar <tipo> mes
total gastos
total ingresos
balance dia
balance semana
balance mes
balance total
borrar <id>
hecha <id>
backup
ayuda
salir
```

## Prioridades pendientes

### Futuro cercano

- Probar Atlas con uso real, varios días (terminal, web, memoria, y ahora el bot de Telegram).
- Solución provisoria ya implementada: el bot arranca solo al iniciar sesión en Windows (Tarea Programada, oculta, ver README). Sigue dependiendo de que la computadora esté encendida; no reemplaza un equipo dedicado.
- Correr el bot en un equipo propio siempre encendido (Raspberry Pi o laptop vieja, con Linux y systemd) sigue pendiente — la solución de Windows es un parche mientras tanto, no la solución final.

### Futuro medio

- Organización de tareas y módulo de estudio.
- Reportes básicos y posible integración con Obsidian.
- Comandos de lenguaje más natural.

### Futuro lejano

- Integración con modelos de IA.
- Automatizaciones con permisos explícitos.
- Voz. El acceso móvil ya existe (interfaz web expuesta a la red local); falta contraseña/login si algún día se expone más allá de esa red.
- Agentes especializados e integraciones externas.

## Decisiones abiertas

- El nombre operativo sigue siendo Atlas; Uma permanece como alternativa futura.
- No se ha definido cuándo ni con qué proveedor integrar IA.
- La evolución de la memoria puede usar SQLite, Markdown, Obsidian u otra solución.
- Falta diseñar formalmente el sistema de permisos y confirmaciones.
- Captura desde el celular: Telegram (en uso) y WhatsApp (Sprint 19, en prueba). Voz sigue sin decidir.
- La división de `main.py` empezó: la lógica pura ya vive en `parsing.py`, `calculations.py` y `formatting.py`. Lo que toca el archivo de datos sigue en `main.py` a propósito: todas las pruebas parchean `atlas.main.DATA_FILE`, así que separarlo (`storage.py`) es un cambio más grande, para hacer aparte.

## Fuente y mantenimiento

Este documento resume la conversación histórica en la que se definió Atlas. Debe
actualizarse cuando cambie una decisión importante; no debe convertirse en un
registro cronológico ni reemplazar `ROADMAP.md`, `CHANGELOG.md` o los ADR.

