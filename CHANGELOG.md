# Changelog

## 0.31.1

- Celular: tocar una pestaña ya no abre el teclado. El cuadro para anotar tenía `autofocus`; ahora el cursor se pone solo cuando hay mouse (en la compu), desde `atlas.js`.
- 1 prueba nueva (487 en total).

## 0.31.0

- Web: **tema minimalista negro y gris**. Fondo casi negro y liso, tarjetas apenas más claras, sin sombras ni degradés, y el botón principal blanco con letra negra. El color queda solo para lo que informa algo: rojo gasto, verde ingreso, y las categorías. Inspirado en el estilo de una app de finanzas que le gustó al usuario (sin copiar su marca).
- Los colores pasan a un solo archivo, `static/tema.css` (antes cada plantilla tenía su copia).
- Celular: **pestañas abajo**: Inicio (números y pagos del mes) · Movimientos · Gráficos (tortas) · Notas. Son links (`?vista=...`): sin JavaScript, y después de anotar, borrar o cambiar el período se vuelve a la misma pestaña. En la compu no aparecen: siguen las tres columnas.
- 8 pruebas nuevas (486 en total).

## 0.30.1

- Telegram: lo que se manda con la compu apagada se guarda con la **hora en que se mandó**, no con la hora en que el bot lo procesa al prenderla. Si es de otro día, la respuesta avisa con qué fecha quedó. También vale cuando Atlas pregunta antes de guardar: cuenta la fecha del mensaje original, no la de la respuesta.
- 6 pruebas nuevas (478 en total).

## 0.30.0

- Web, Finanzas: en la compu la página pasa a **tres columnas**: los balances a la izquierda (con "Este mes" destacado), las tortas y los pagos en el centro, y **Movimientos a la derecha**, siempre abierto y con scroll propio. Entre 900 y 1100px de ancho los balances quedan arriba y Movimientos al costado. En el celular no cambia nada: una columna, con Movimientos plegado.
- CSS puro (grid y `::details-content`); un navegador que no lo soporte conserva el botón "Ver".
- 1 prueba nueva (472 en total).

## 0.29.5

- Web, Finanzas: **Movimientos arranca plegado**. Cerrado es una barra con la cantidad y el último movimiento (ej. "5 · último: farmacia −$8.000") y un botón **"Ver ⌄"** que pasa a **"Ocultar"**. Es un `<details>` sin JavaScript, con otro diseño que el "▶ Ver registros" de antes, que no gustaba. Se abre solo al elegir una pestaña o al volver de borrar o cambiar algo, para seguir donde se estaba.
- "Seleccionar" pasa a una fila propia debajo de las pestañas.
- 1 prueba nueva (471 en total).

## 0.29.4

- Web, Finanzas: las tortas van antes que **Pagos del mes**. Orden nuevo: balances, período, tortas, pagos del mes, movimientos.
- 1 prueba nueva (470 en total).

## 0.29.3

- Web, Pagos del mes: el campo **Categoría** al agregar un gasto fijo o una deuda sugiere las categorías de gasto que ya existen. Caso real: una deuda "Alquiler Noviembre" con categoría "Casa" dejaba su pago en una porción distinta de "alquiler", y en la torta no se sumaban.
- 1 prueba nueva (469 en total).

## 0.29.2

- Web, Finanzas: el filtro **Todos · Gastos · Ingresos** de Movimientos pasa a ser pestañas a todo el ancho (línea debajo; la activa en rojo para gastos y verde para ingresos). Siguen siendo links, así que después de borrar o cambiar algo se vuelve a la misma pestaña.
- Las dos tortas (gastos e ingresos por categoría) quedan **lado a lado**; en una pantalla angosta como la del celular vuelven a ir una debajo de la otra (CSS grid `auto-fit`).

## 0.29.1

- Web: las casillas para marcar varios y la barra de marcados quedan escondidas hasta tocar **"Seleccionar"** (que pasa a decir "Listo" para volver a esconderlas). En Movimientos, Notas y la página de cada categoría. CSS puro, sin JavaScript. Pedido de uso real: las casillas a la vista molestaban.
- 1 prueba nueva (468 en total).

## 0.29.0

- Web, Finanzas: las pestañas "Gastos / Ingresos" + "Ver registros" se reemplazan por una sola ventana **Movimientos**, siempre visible, con gastos e ingresos juntos ordenados por fecha (un gasto cargado con otra fecha queda en su lugar) y un filtro **Todos · Gastos · Ingresos** con la cantidad de cada uno. Pedido de uso real: había que elegir pestaña y desplegar cada vez.
- Rediseño de cada fila: descripción con su categoría, fecha legible ("Hoy", "Ayer", "7 dic") y el monto a la derecha con signo y color (−rojo gasto, +verde ingreso); "Categoría · Borrar" pasan a ser links chicos en vez de botones.
- Notas no cambia (sigue con pestañas y "Ver registros" plegado, como se había pedido).
- Hasta 30 movimientos; si hay más, lo avisa.
- 6 pruebas nuevas (467 en total).

## 0.28.2

- `ayuda` ya no muestra la sección "Para anotar" (ejemplos de cómo escribir un gasto o una tarea): el usuario ya sabe anotar y en la ayuda confundía. Cambia igual en la web, Telegram y la terminal (comparten el texto). Los ejemplos siguen en el README.

## 0.28.1

- Web: "Otra fecha" pasa a ser un ícono 📅 discreto dentro del cuadro para escribir. Al tocarlo se abre el calendario del navegador (`showPicker`); la fecha elegida se ve en el ícono ("📅 3/12"). Sin JavaScript, aparece el campo de fecha común en el mismo lugar.

## 0.28.0

- Web: "📅 Otra fecha" debajo del cuadro para escribir, para cargar algo de otro día (ej. un gasto de hace unos días). Así cuenta en el balance del día, semana y mes correctos y en la torta del mes que corresponde. Vacío = hoy; no acepta fechas futuras; vuelve a "hoy" después de guardar. El mensaje de guardado lo aclara ("con fecha 03/12/2026").
- Aplica a gastos, ingresos, notas, ideas y tareas (`save_entry(..., fecha=...)`). Un recordatorio ya tiene su propia fecha y la ignora. Por ahora solo en la web.
- 9 pruebas nuevas (461 en total).

## 0.27.0

- Web: confirmar un borrado ya no cambia de pantalla: aparece una **burbuja** sobre la misma página (`<dialog>`) con lo que se va a borrar, "Cancelar" (elegido de entrada) y "Sí, borrar". Sirve para borrar uno, varios marcados y para "Quitar" un pago. Sin JavaScript sigue la página de confirmación de siempre. Pedido de uso real: cambiar de pantalla desenfocaba.
- Los scripts de la web pasan a un solo archivo, `static/atlas.js` (antes, el de "Todos" estaba copiado en dos plantillas). Los textos se escriben con `textContent`, nunca como HTML.
- `assign_missing_ids()`: numera los registros viejos sin id (de antes de que existieran), que la web no podía borrar ni editar. Se aplicó una vez a los datos reales (17 registros, con backup previo).
- 6 pruebas nuevas (452 en total).

## 0.26.0

- Pagos: un gasto fijo se puede pagar en partes dentro del mes ("Pagos por mes": 1 a 4). Pensado para la cuota del auto, la mitad cada dos semanas. Se carga el monto total del mes; "Pagar" trae escrita la parte que toca y la tarjeta muestra "pago 1 de 2 este mes". El mes queda pagado (y la cuota se cuenta) al completar los pagos; "Falta pagar" suma solo lo que queda.
- Se cuentan pagos, no se suman montos: así un fijo de monto variable (la tarjeta) queda pagado aunque el resumen sea distinto de lo cargado.
- 10 pruebas nuevas (446 en total).

## 0.25.0

- Web: la sección "Plata" pasa a llamarse **Finanzas**, y los pagos dejan de ser una página aparte: ahora son el bloque **"Pagos del mes"**, debajo de los balances. Arriba, lo que falta pagar (primero los fijos por día de vencimiento, después las deudas) con su botón "Pagar"; plegados: "Ya pagados este mes", "Terminados" y "+ Agregar gasto fijo o deuda".
- El menú queda en dos: Finanzas · Notas. `/pagos` redirige al bloque (`/#pagos`), por si quedó guardada.
- 1 prueba nueva neta (436 en total).

## 0.24.1

- Web: casilla "Todos" y contador ("3 marcados") en la barra de marcados. Es el primer JavaScript de la web, a propósito chico y opcional: sin él la página funciona igual (la casilla queda escondida). Verificado en Edge.
- 1 prueba nueva (435 en total).

## 0.24.0

- Web: después de borrar, cambiar una categoría o marcar una tarea como hecha, se vuelve a la **misma pestaña, con la lista abierta y en el mismo lugar** (`?tab=...#registros`), en vez de arriba de todo en la primera pestaña. Pedido de uso real.
- Marcar varios: cada tarjeta tiene una casilla y arriba de la lista una barra con acciones para los marcados: cambiar categoría (gastos e ingresos), marcar hechas (tareas) y borrar. También en la página de cada categoría, para ordenar "Sin categoría" de a muchos.
- Borrar (uno o varios) sigue pasando por la confirmación, que ahora lista todo lo que se va a borrar. El archivo se reescribe una sola vez (`delete_entries`).
- Sin JavaScript: las casillas se unen al formulario de la barra con el atributo `form`.
- 10 pruebas nuevas (434 en total).

## 0.23.0

- Web: notas, ideas, tareas, recordatorios y balance diario pasan a su propia página, **Notas** (`/notas`). La principal queda solo para la plata (balances, tortas, gastos e ingresos). Pedido de uso real: las notas e ideas mezcladas con los ingresos no se distinguían.
- Menú arriba en las tres páginas: Plata · Pagos · Notas (reemplaza el botón "Pagos ›").
- El cuadro para escribir está en las dos; después de guardar (o de un comando como `ayuda`) te quedás en la página donde estabas. Marcar una tarea como hecha o borrar una nota vuelve a Notas.
- Los registros siguen colapsados detrás de "Ver registros" (pedido anterior); en Notas se muestran hasta 30 por tipo en vez de 10.
- 9 pruebas nuevas (424 en total).

## 0.22.0

- Web: página nueva **Pagos** (`/pagos`, con un botón "Pagos ›" arriba en la principal) para gastos fijos y deudas.
  - Gasto fijo: monto mensual, día de vencimiento opcional y, si es en cuotas, la cantidad total y las ya pagadas antes de usar Atlas (muestra "cuota 8 de 36" y cuánto falta en total). Al pagar la última cuota pasa a "Terminados".
  - Deuda: total a devolver, se puede pagar en partes; muestra el saldo.
  - Arriba: cuánto falta pagar este mes y cuánto se debe en total.
- Cada pago es un gasto normal con `pago_de` (entra en balances y en la torta). Un fijo sin categoría usa su nombre; una deuda, "deudas". Un compromiso en sí no suma como gasto.
- El estado (pagado este mes, vencido, cuotas, saldo) no se guarda: se calcula de los pagos (`commitment_status`), así no hay que correr nada al cambiar de mes.
- No se puede pagar dos veces un fijo en el mismo mes ni algo ya terminado (doble toque en el celular).
- 32 pruebas nuevas (415 en total).

## 0.21.1

- Web: tema oscuro suave (gris casi neutro, con un degradé apenas violeta) en vez del claro, en las tres páginas. Verde y rojo de los montos más claros, para que se lean sobre fondo oscuro. Pedido de uso real: el fondo claro se veía "todo blanco".

## 0.21.0

- Web: "Gastos por categoría" e "Ingresos por categoría" ahora son una torta (dona) con el total en el centro, en vez de la barra apilada. Sigue sin JavaScript (`conic-gradient` armado en `web.py`).
- Cada categoría de la leyenda es un link a su página (`/categorias/ver`): total, cantidad y cada registro, respetando el filtro de período. Ahí se puede pasar cada registro a otra categoría con un toque (o escribir una nueva), y la página vuelve a sí misma para seguir ordenando. Pensado sobre todo para vaciar "Sin categoría".
- 12 pruebas nuevas (383 en total).

## 0.20.0 (en prueba, sin conectar todavía)

- Bot de WhatsApp (`src/atlas/whatsapp_bot.py`), con la API oficial de Meta. Entiende lo mismo que el bot de Telegram, con los mismos botones. Falta el alta en Meta y el túnel (ver README): hasta entonces no recibe nada.
- Seguridad: solo escucha en `127.0.0.1:5001` (separado de la web), rechaza los pedidos sin la firma de Meta (`X-Hub-Signature-256`), solo le responde al número configurado y, si falta alguna variable, no procesa nada.
- Si Meta manda el mismo mensaje dos veces (reintenta cuando no le contestan rápido), se guarda una sola vez.
- Los recordatorios y el balance diario creados desde WhatsApp avisan por Telegram, y la confirmación lo aclara.
- Las respuestas largas (un `listar` grande) se dividen en varios mensajes; audios, fotos y stickers reciben "Por ahora solo entiendo mensajes de texto".
- La conversación (preguntas, botones, confirmación de borrado) se movió de `telegram_bot.py` a `conversation.py` para que la usen los dos bots sin copiarla. Las pruebas del bot de Telegram no cambiaron.
- 32 pruebas nuevas (371 en total).

## 0.19.1

- La ayuda es más corta: solo los comandos y cuatro ejemplos de cómo anotar. Se sacaron los ejemplos de recordatorio y balance diario (siguen funcionando igual) y las explicaciones entre paréntesis. `salir` aparece solo en la terminal, donde sirve.
- La interfaz web puede arrancar sola al iniciar sesión en Windows, igual que el bot (`scripts/iniciar_web.ps1`, tarea "Atlas - Web").

## 0.19.0

- Gastos e ingresos sin escribir el tipo: `comida 7000` se guarda como gasto y `uber 32000` como ingreso, si esa palabra ya se usó antes en un gasto o ingreso (en la descripción o como categoría). Atlas no tiene palabras predefinidas: aprende de lo que ya guardaste.
- Si la palabra nunca se usó (o se usó en gastos y en ingresos), el bot pregunta una sola vez con botones **Gasto / Ingreso / Nota**, o se puede contestar escribiendo "gasto"/"ingreso"/"nota". Desde ahí ya la reconoce. La terminal y la web, por ahora, la guardan como nota.
- No cuentan los montos menores a 100 (para que "comida para 4" no sea un gasto de $4) ni los mensajes de varias líneas.
- Arreglado: "tarjeta 57000" se tomaba como un error de tipeo de "tarea" y Atlas preguntaba "¿Quisiste escribir 'tarea: 57000'?".
- Arreglado: un gasto sin descripción heredaba la categoría del último gasto sin descripción ("Sin descripción" contaba como palabras en común).
- 22 pruebas nuevas (339 en total).

## 0.18.0

- La categoría de un gasto o ingreso puede ir en cualquier lugar: `gasto: #tarjeta 57000 carrefour` vale igual que `gasto: 57000 carrefour #tarjeta`. Antes solo funcionaba al final: al principio daba "No pude detectar el monto", y en el medio se comía la descripción sin avisar.
- La categoría pasa a ser una sola palabra (la primera `#palabra`). Para varias, con guion: `#gastos-fijos`. Ninguna categoría guardada tenía más de una palabra.
- El monto acepta `$` adelante (`$57000`, `$ 57.000`).
- Bot: si hay una pregunta "¿Quisiste escribir...?" pendiente y se manda otro mensaje en vez de responder, ese mensaje se procesa normal y se avisa que el original no se guardó. Antes el original quedaba como nota y el mensaje nuevo se perdía.
- Bot: tocar "Sí"/"No" en una pregunta vencida (por ejemplo, después de reiniciar el bot) avisa que hay que mandar el mensaje de nuevo. Antes no hacía nada, y Telegram devolvía un `400 Bad Request` que cortaba el procesamiento.
- Bot: cada línea del log tiene fecha y hora.
- 11 pruebas nuevas (317 en total).

## 0.17.2

- Se dividió `main.py` (de 1674 a unas 970 líneas): la lógica pura se movió a `parsing.py`, `calculations.py` y `formatting.py`. El código se movió sin reescribirlo (se verificó que cada función es idéntica a la original) y `main.py` sigue exponiendo los mismos nombres, así que `web.py`, `telegram_bot.py` y las pruebas no cambiaron.
- `main.py` agrega `src/` al path cuando se ejecuta como script, igual que `web.py`; sin eso, `python src/atlas/main.py` fallaba con `ModuleNotFoundError` después de la división.
- Las dos pruebas de `filter_by_period` que simulaban la fecha ahora parchean `calculations.date` (la función cambió de módulo).
- Prueba nueva que arranca Atlas como script, como dice el README: ninguna otra lo cubría porque `conftest.py` agrega `src/` al path.
- Pendiente a propósito: separar lo que toca el archivo de datos (`storage.py`).

## 0.17.1

- Seguridad: el bot de Telegram ahora solo le responde al chat configurado en `ATLAS_TELEGRAM_CHAT_ID`. Antes le respondía a cualquiera que conociera su `@usuario`: podía ver los gastos con `balance dia` o `listar`, y borrar registros. Los mensajes y botones de otros chats se ignoran sin responder, y se deja en el log el id del chat (nunca el contenido). Si la variable falta, el bot no responde a nadie.
- Seguridad: la interfaz web ya no arranca con `debug=True`. Con `host="0.0.0.0"`, el modo debug de Flask dejaba una consola que ejecuta código al alcance de toda la red.
- 9 pruebas nuevas.

## 0.17.0

- Las categorías se normalizan a minúsculas automáticamente al guardarse (captura, inferencia automática, y edición manual): "Nafta" y "nafta" eran dos categorías distintas sin ninguna forma de notarlo, encontrado revisando datos reales.
- Nuevo: "Unir categorías" en la web, debajo de la barra apilada de cada tipo (gasto/ingreso) — junta dos categorías existentes en una sola, pensado justo para arreglar casos como el de arriba que ya habían quedado separados.
- El botón "Categoría" de cada tarjeta pasa de un campo de texto libre a un `<select>` con las categorías que ya existen (con un campo aparte para escribir una nueva si hace falta) — reduce que se generen duplicados por tipeo a futuro.
- 14 pruebas nuevas (296 en total).

## 0.16.0

- Rediseño de las tarjetas de gasto/ingreso en la web: el monto va primero y en negrita, ya no se repite el tipo entre corchetes (redundante dentro de la pestaña Gastos/Ingresos), y la categoría pasa de texto plano `#auto` a una pastilla de color — mismo color que usa en la barra apilada de "por categoría".
- Nuevo: se puede cambiar (o borrar) la categoría de un gasto o ingreso ya guardado, con un botón "Categoría" en la tarjeta (sin JavaScript — un `<details>` que despliega un formulario chico). Antes solo se podía categorizar al crear el registro.
- 13 pruebas nuevas (282 en total).

## 0.15.0

- Nueva sección en la web: gastos e ingresos por categoría, como una barra horizontal apilada (no una torta — más fácil de comparar tamaños entre categorías) con una leyenda de monto y porcentaje por categoría. Respeta el filtro de período ya existente (Todo/Hoy/Este mes).
- Las entradas sin categoría se agrupan en "Sin categoría", visible en la barra — un recordatorio visual de qué falta categorizar.
- Colores de categoría de una paleta validada para contraste y daltonismo (ocho colores de identidad, fijos por orden alfabético de la categoría, para que no cambien solo porque una categoría pasó a ser más grande o chica que otra); más de 8 categorías reales, las más chicas se juntan en "Otras". Sin JavaScript, igual que el resto de la web — el detalle al pasar el mouse usa el atributo nativo del navegador, y los valores ya están siempre visibles en la leyenda.
- 10 pruebas nuevas (269 en total).

## 0.14.0

- Las categorías de gastos e ingresos ahora se infieren solas: después de etiquetar "nafta" como `#auto` una sola vez, los próximos gastos que digan "nafta" se categorizan como "auto" sin volver a escribir el `#`. Separado por tipo (gasto/ingreso nunca se mezclan) y sin contar palabras de relleno ("en", "el", "la", etc.) como señal, para no cruzar categorías por accidente.
- El mensaje de confirmación al guardar ("Guardado como gasto.") ahora muestra la categoría cuando hay una (`Guardado como gasto (#auto).`), puesta a mano o inferida, igual en los tres canales — antes solo la mostraba la web, y con el nombre interno del tipo a veces con guion bajo.
- 11 pruebas nuevas (259 en total).

## 0.13.0

- Categoría opcional en gastos e ingresos: `gasto: 5000 nafta #auto` (puede tener varias palabras, ej. `#gastos fijos`). Si no se pone, todo sigue funcionando exactamente igual que antes.
- `format_entry_summary` muestra la categoría al final (`[gasto] $5.000 - nafta #auto`) en los tres canales, así se puede diferenciar a simple vista dentro de una misma sección (ej. Gastos) sin abrir cada registro.
- 10 pruebas nuevas (248 en total).

## 0.12.0

- `listar tarea` / `listar gasto` (singular) ya se reconoce igual que `listar tareas` / `listar gastos`. Encontrado revisando el archivo de datos real: pasó 4 veces y las 4 terminó guardado como nota suelta en vez de listar algo.
- Gastos e ingresos ahora aceptan la descripción antes del monto (`gasto: nafta 12000`, no solo `gasto: 12000 nafta`) — mismo hallazgo: es como se habla en la vida real, y pasó varias veces.
- Nuevo comando `balance semana` (lunes a domingo), a los tres canales, más el chip "Esta semana" en el resumen de la web. Motivado por dos tareas reales que el usuario se había creado a sí mismo para acordarse de hacer este cálculo a mano.
- 16 pruebas nuevas (238 en total).

## 0.11.0

- Las pestañas por tipo de la web ahora incluyen Recordatorios y Balance diario (se podían crear y listar por el composer, pero no aparecían en ninguna pestaña desde que se agregaron).
- Rediseño visual de la web: cada tipo tiene su propio color de acento (antes todo era el mismo celeste genérico), una marca simple arriba, y el resumen de balance pasó de texto plano a chips.
- A pedido: los registros de cada pestaña ya no se muestran directamente al entrar — quedan detrás de "Ver registros" (desplegable, se puede volver a colapsar).
- El resumen ahora también muestra el chip "Siempre" (balance de toda la vida), que se había quedado afuera cuando se agregó el comando `balance total`.
- Se corrigió el mensaje "Guardado como balance_diario." (mostraba el nombre interno con el guion bajo); ahora dice "Guardado como balance diario."
- Solución provisoria para no depender de abrir una terminal cada vez: el bot puede arrancar solo al iniciar sesión en Windows (Tarea Programada, oculto, con reintento si se cae). El token nunca se escribe en ningún archivo — se persiste como variable de entorno de usuario (`setx`). Ver README.
- 4 pruebas nuevas (222 en total).

## 0.10.0

- Nuevo comando `total ingresos`, simétrico a `total gastos` (antes solo existía para gastos, sin una forma directa de preguntar "¿cuánto ingresé?").
- Nuevo comando `balance total`: ingresos, gastos y balance de toda la vida, sin filtrar por fecha — complementa a `balance dia`/`balance mes`, que solo cubrían el día y el mes actual.
- `calculate_total_income` y `calculate_total_balance` reusan la misma lógica que ya existía (`_sum_income_and_expenses`), sin duplicar nada.
- 11 pruebas nuevas (218 en total).

## 0.9.0

- Nuevo tipo de captura: `balance diario: 23:00` — configura un aviso automático con el balance de hoy, todas las noches a esa hora. Reusa `calculate_balance`/`format_balance_summary`, los mismos que ya usa `balance dia`.
- Se guarda en `entries.jsonl` como un registro más (`balance_diario`), pero es una **configuración**, no un historial: volver a mandarlo con otra hora actualiza el registro existente de ese chat en vez de sumar uno nuevo (si no, mandaría el balance dos veces por noche).
- **Solo el bot de Telegram puede avisar de verdad**, igual que los recordatorios: en el mismo loop que ya revisa mensajes y recordatorios vencidos (cada ~30 segundos), ahora también revisa si ya llegó la hora configurada y todavía no se mandó hoy. Si el bot no estaba corriendo a esa hora, lo manda tarde en vez de perderlo.
- La terminal y la web pueden crear la configuración, pero no tienen forma de avisar en el momento exacto — misma limitación conocida que los recordatorios.
- 31 pruebas nuevas (207 en total).

## 0.8.0

- Se sacó la memoria (`recordar`/`que recordás`/`olvidar`): nunca se usó en la práctica, y lo que el usuario quería de verdad era otra cosa — un recordatorio con alarma, no un dato fijo para consultar.
- Nuevo tipo de captura: `recordatorio: 19/10 08:00 sacar la basura`. Se guarda como cualquier otro registro (mismo `entries.jsonl`, con id, se puede listar y borrar), pero con fecha/hora de aviso.
- **Solo el bot de Telegram puede avisar de verdad**: en el mismo loop que ya consulta mensajes (cada ~30 segundos), revisa si hay recordatorios vencidos y, si hay, manda el mensaje solo — sin hilos ni procesos nuevos. Si el bot no estaba corriendo a esa hora, avisa tarde en vez de perderlo.
- La terminal y la web pueden crear y listar recordatorios, pero no tienen forma de "sonar" una alarma (no hay nadie mirando en el momento exacto) — es una limitación conocida, no un bug.
- `listar recordatorios` funciona en los tres canales.
- 17 pruebas nuevas, 4 viejas (de la memoria) eliminadas (176 en total).

## 0.7.3

- `listar gastos:` (con los dos puntos de más, un error natural de cometer porque el resto de Atlas sí usa `:` para capturar) ya se reconoce igual que `listar gastos`. Caso real reportado con el bot.
- Lo mismo para cualquier comando fijo con `:` de más al final (`ayuda:`, `backup:`, `total gastos:`, etc.), sin afectar a `recordar <algo>: <valor>` (que sí necesita su `:` en el medio).
- 6 pruebas nuevas (167 en total).

## 0.7.2

- `handle_command` ahora tolera errores de tipeo y palabras de más en los comandos fijos de solo lectura (`ayuda`, `total gastos`, `balance dia`/`mes`, `backup`, `que recordás`): por ejemplo "total de gatos" ya se reconoce como `total gastos`, en vez de guardarse como nota. Caso real reportado usando el bot.
- No se confunde con `listar` (que tiene su propio parser): "listar gastos" nunca se interpreta como "total gastos", aunque comparten la palabra "gastos".
- 8 pruebas nuevas (163 en total).

## 0.7.1

- Se corrigió un bug real que tiraba abajo el bot de Telegram entero: un corte de conexión (`ConnectionResetError`) no estaba entre los errores que el loop sabe absorber. Ahora cualquier error de red (no solo timeout) se absorbe y reintenta, con una pequeña espera antes de reintentar.
- El `/start` automático de Telegram (se manda solo al abrir el chat la primera vez) ya no se guarda como nota: el bot responde con un saludo.
- `HELP_TEXT` (compartido entre terminal, web y bot) se achicó: se sacó el bloque de "cómo capturar" (una vez que se sabe usar, sobra) y se condensaron las variantes de `listar`/`balance`.
- 2 pruebas nuevas (155 en total).

## 0.7.0

- Nuevo bot de Telegram opcional (`src/atlas/telegram_bot.py`): deja capturar y consultar Atlas desde un chat, sin abrir ninguna app dedicada. Reusa exactamente la misma lógica que la terminal y la web (`save_entry`, `detect_entry_type`, `handle_command`, etc.), no duplica nada.
- Usa "long polling" (el bot le pregunta a Telegram, no al revés): no necesita ningún servidor público ni configuración de red, a diferencia de WhatsApp/Messenger. Corre con el token en `ATLAS_TELEGRAM_TOKEN` (nunca versionado).
- La confirmación de errores de tipeo y de borrado usan botones inline reales de Telegram, no texto.
- `handle_command()` se movió de `web.py` a `main.py` para que la terminal, la web y el bot compartan la misma interpretación de comandos sin duplicarla.
- No se agregó ninguna dependencia nueva: la API de Telegram se habla con `urllib` de la librería estándar.
- 13 pruebas nuevas del bot (153 en total).

## 0.6.5

- La respuesta de `ayuda` en la web ya no aparece desplegada de una: queda colapsada (`<details>`/`<summary>`, sin JavaScript) con un "Ver comandos disponibles" para abrirla cuando quieras. El resto de las respuestas (balance, listar, etc.) siguen abiertas, como antes.
- 2 pruebas nuevas (140 en total).

## 0.6.4

- Las secciones por tipo (Gastos, Ingresos, Tareas, Ideas, Notas) pasan de estar todas apiladas a ser **pestañas**: se ve una a la vez, con la cantidad de registros en la etiqueta. Hecho con CSS puro (radios ocultos + `:checked`), sin JavaScript.

## 0.6.3

- El composer de la web ahora entiende los mismos comandos que la terminal, no solo capturas nuevas: `ayuda`, `listar [tipo] [período]`, `total gastos`, `balance dia`/`mes`, `backup`, `borrar <id>`, `hecha <id>`, `recordar/que recordás/olvidar`. La respuesta aparece como una burbuja de chat.
- El panel principal pasa de un feed mezclado con filtro de tipo a **secciones divididas por tipo** (Gastos, Ingresos, Tareas, Ideas, Notas), cada una con sus últimos registros. El filtro de período (hoy/mes/todo) sigue existiendo, ahora como pestañas simples.
- Se extrajeron `HELP_TEXT` y `calculate_total_expenses()` en `main.py` para que la terminal y la web muestren exactamente lo mismo sin duplicar el texto ni el cálculo.
- Se agregaron 10 pruebas del nuevo intérprete de comandos y las secciones (138 en total).

## 0.6.2

- Se corrigió un bug real que rompía la interfaz web por completo (500 en todas las páginas): los registros guardados antes de que existiera el campo `id` (de versiones viejas de Atlas) hacían explotar la plantilla al intentar armar los botones "Hecha"/"Borrar" con un id inexistente. Confirmado y verificado directamente contra una copia del archivo de datos real.
- Esos registros viejos ahora se muestran igual que en la terminal, sin botones de acción (no se pueden borrar/marcar por id porque nunca tuvieron uno).
- Se agregó una prueba que reproduce exactamente este caso (una tarea sin `id`).

## 0.6.1

- La interfaz web detecta errores de tipeo (igual que la terminal: sin ":", en plural, o con un typo real) y pregunta antes de guardar, con una burbuja tipo chat en vez de guardar directo como nota. `/agregar/confirmar` resuelve la respuesta.
- Rediseño visual: el composer pasa a ser un cajón de texto redondeado con botón de enviar (sin la palabra "Guardar"), y el listado pasa de tabla a tarjetas. El balance y los filtros bajan de prioridad visual.
- Se agregó `<meta name="viewport">` a las dos plantillas: sin esto, el celular mostraba la página en miniatura (bug real, detectado probando desde el celular).
- CSS responsive (el formulario y el resumen de balance se apilan en pantallas chicas).
- El servidor ahora escucha en la red local (`0.0.0.0`), no solo en `127.0.0.1`, para poder abrirlo desde el celular en la misma wifi — decisión explícita, no hay contraseña todavía. Al arrancar, imprime la URL para el celular y una advertencia.
- Se agregaron 4 pruebas (127 en total).

## 0.6.0

- Nueva interfaz web local opcional (`src/atlas/web.py`), con Flask. Usa las mismas funciones que la terminal (`save_entry`, `load_entries`, `calculate_balance`, etc.); no duplica lógica, solo cambia cómo se muestra.
- Cubre: capturar, listar con filtro de tipo/período, balance de hoy y del mes, borrar (con página de confirmación antes de borrar de verdad) y marcar tareas como hechas.
- Corre solo en `127.0.0.1`, nunca expuesta a la red.
- Quedan afuera de esta versión (se siguen usando por terminal): la detección de errores de tipeo, `recordar`/`que recordás`/`olvidar` y `backup`.
- Se extrajo `format_entry_summary()` de `show_entries()` para que la terminal y la web compartan la misma lógica de formato.
- Flask se agrega como dependencia de runtime (antes Atlas no tenía ninguna); la terminal sigue sin necesitar nada.
- Se agregaron 11 pruebas de las rutas web (123 en total).

## 0.5.0

- Memoria local simple: `recordar <algo>: <valor>` guarda un hecho (clave -> valor) en `data/memory.json`, separado de `entries.jsonl` porque no es un registro cronológico, es información que se actualiza (recordar de nuevo pisa el valor anterior, no lo duplica).
- `que recordas` lista todo lo guardado; `olvidar <algo>` borra un hecho puntual.
- La escritura de memoria es atómica, igual que `entries.jsonl` (archivo temporal + reemplazo).
- `data/memory.json` queda afuera de Git.
- Se agregaron 13 pruebas (112 en total).

## 0.4.4

- `listar` ahora acepta un filtro de período: `listar hoy`, `listar mes`, `listar tareas hoy`, `listar gastos mes`, etc.
- Se quitó `normalize_list_type` (quedó redundante): `parse_list_command` ya cubre lo mismo y además el período.
- Se agregaron 11 pruebas (parseo del comando y filtro por período).

## 0.4.3

- Nuevo comando `backup`: copia `data/entries.jsonl` a un archivo con fecha y hora (`entries.<timestamp>.bak.jsonl`), sin tocar el original. Nunca sobrescribe un backup anterior.
- Los backups quedan afuera de Git (`.gitignore`), igual que el archivo de datos real.
- Se agregaron 5 pruebas.

## 0.4.2

- Nuevo comando `balance mes`: igual que `balance dia`, pero agrupa ingresos y gastos de todo el mes actual en vez de solo el día de hoy.
- `calculate_balance` y `calculate_monthly_balance` ahora comparten la misma lógica de suma (`_sum_income_and_expenses`), solo cambia el prefijo de fecha que se usa para filtrar.
- Se agregaron 3 pruebas para el balance mensual.

## 0.4.1

- `borrar <id>` y `hecha <id>` ya no pierden líneas que Atlas no puede leer: antes, al reescribir el archivo, esas líneas se eliminaban sin avisar.
- La reescritura del archivo de datos ahora es segura: se escribe a un archivo temporal y se reemplaza al final, así una falla a mitad de camino no deja el archivo vacío.
- Se agregaron 6 pruebas de reescritura segura.

## 0.4.0

- Cada registro ahora tiene un `id` estable (antes `listar` numeraba 1..10 de nuevo cada vez, sin forma de referirse a un registro puntual).
- Nuevo comando `borrar <id>`: pide confirmar con `confirmar borrado` antes de borrar de verdad. Cualquier otra respuesta cancela sin tocar nada.
- Nuevo comando `hecha <id>`: marca una tarea como completada (`listar` la muestra con `[x]`).
- `listar` muestra el `#id` real de cada registro en vez de una posición que cambiaba en cada llamada.
- Se agregaron 14 pruebas: ids, borrado, marcado de tareas y el parseo de `<comando> <id>`.

## 0.3.0

- Se agregaron ingresos: `ingreso: 100000 uber` (mismo parser seguro que los gastos).
- Se agregó el comando `listar ingresos`.
- Se agregó el comando `balance dia` (ingresos, gastos y balance de hoy).
- `format_money` ahora muestra bien los montos negativos (`-$5.000`).
- Si escribís un comando casi bien (`gasto 15000 nafta` sin los dos puntos, `gastos:` en plural, o incluso con un error de tipeo como `gsato`), Atlas pregunta a qué te referías antes de guardar nada; si confirmás, lo guarda bien tipado (con monto y descripción), y si no, lo guarda tal cual como nota.
- Se agregaron 62 pruebas: ingresos, balance, guardado/lectura (con archivo temporal) y la detección/corrección de formato (incluye un caso documentado de falso positivo: "área" se confunde con "tarea:", y el costo es solo una pregunta de más).

## 0.2.1

- Se corrigieron dos bugs del parser de gastos: no reconocía "Gasto:" en mayúscula y "15.5" se guardaba en silencio como $15.500.
- Se agregaron pruebas automatizadas para las funciones de `main.py`.
- Se formateó `src/atlas/main.py` con Black.
- Se agregó `requirements-dev.txt` para las dependencias de desarrollo.
- Se unificó la carpeta de documentación a `docs/` (antes `Docs/`).
- Se limpió el historial de Git para quitar `data/entries.jsonl`.

## 0.2.0

- Se agregaron gastos estructurados.
- Se agregó el comando "total gastos".
- Se mejoró la forma en la que Atlas guarda el monto y la descripción de cada gasto.

## 0.1.0

- Se agregó la captura rápida de notas, ideas, tareas y gastos.
- Se agregaron comandos para listar registros.
- Se protegió `data/entries.jsonl` para evitar subir datos personales a GitHub.
