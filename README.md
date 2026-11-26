# Atlas

Atlas es un proyecto personal y modular cuyo objetivo es ayudarme a potenciar mis capacidades.
No se busca crear solo un chatbot, sino una base gradual y mantenible para evolucionar a un asistente inteligente.

## Cómo ejecutar

### Terminal (sin dependencias)

```bash
python src/atlas/main.py
```

Escribí `ayuda` dentro de Atlas para ver los comandos disponibles.

### Interfaz web local (opcional)

Usa la misma lógica que la terminal, solo cambia cómo se muestra. Necesita
Flask (`pip install -r requirements.txt`).

```bash
pip install -r requirements.txt
python src/atlas/web.py
```

Al arrancar, muestra dos direcciones: una para esta computadora
(`127.0.0.1`) y otra para abrir desde el celular en la misma wifi. **No hay
contraseña ni login**: cualquier otro dispositivo en esa misma red podría
ver y borrar los datos mientras el servidor esté corriendo — es una
decisión aceptada a propósito para una red hogareña, no un descuido. Si
alguna vez se expone más allá de la red de casa, hay que resolver
autenticación antes.

Si desde el celular no carga, puede ser el Firewall de Windows bloqueando
la conexión entrante la primera vez (suele preguntar si permitir la app).

Después abrí `http://127.0.0.1:5000/` en el navegador.

### Bot de Telegram (opcional)

Deja capturar y consultar Atlas desde un chat de Telegram, sin abrir ninguna
otra app. No usa ninguna dependencia nueva (solo `urllib`, de la librería
estándar), y no necesita ningún servidor público: consulta a Telegram cada
tanto en vez de que Telegram te llame a vos.

1. Hablale a **@BotFather** en Telegram, pedile un bot nuevo (`/newbot`), y
   guardá el token que te da.
2. Corré Atlas con ese token en una variable de entorno (nunca lo escribas
   directo en un archivo):
   ```bash
   # PowerShell
   $env:ATLAS_TELEGRAM_TOKEN = "el-token-que-te-dio-botfather"
   python src/atlas/telegram_bot.py

   # bash
   export ATLAS_TELEGRAM_TOKEN="el-token-que-te-dio-botfather"
   python src/atlas/telegram_bot.py
   ```
3. Buscá tu bot en Telegram y escribile — entiende lo mismo que la terminal
   y la web (`gasto: 15000 nafta`, `ayuda`, `listar`, `balance dia`, etc.).

**Quién puede usar el bot (importante):** Telegram deja que cualquiera le
escriba a un bot si conoce su `@usuario`. Por eso Atlas solo le responde al chat
que vos configures, y a los demás los ignora sin contestar nada. Se hace una vez:

1. Arrancá el bot y escribile algo desde tu Telegram. Vas a ver en el log
   (`logs/bot.log`) una línea como `ignoré un mensaje del chat 123456789`:
   ese número es tu chat_id.
2. Configuralo y reiniciá el bot:
   ```powershell
   setx ATLAS_TELEGRAM_CHAT_ID "123456789"
   ```
   (en bash: `export ATLAS_TELEGRAM_CHAT_ID="123456789"`)

Mientras no esté configurado, el bot **no le responde a nadie** (falla cerrado).

**Recordatorios con alarma:** `recordatorio: 19/10 08:00 sacar la basura`
guarda un aviso para esa fecha y hora. **Solo el bot de Telegram puede
avisarte de verdad** (revisa recordatorios vencidos mientras está corriendo)
— la terminal y la web pueden crear y listar recordatorios, pero no pueden
sonar una alarma. Si el bot no estaba corriendo a esa hora, te avisa tarde
en vez de perderlo.

**Balance diario automático:** `balance diario: 23:00` configura un aviso
con el balance de hoy, todas las noches a esa hora. Es una configuración
(una por chat): mandarlo de nuevo con otra hora actualiza la que ya había
en vez de sumar una segunda. Misma limitación que los recordatorios: solo
el bot de Telegram puede avisar de verdad, y si no estaba corriendo a esa
hora, avisa tarde en vez de perderlo.

**Arranque automático (Windows, provisorio):** mientras Atlas no tiene un
equipo propio siempre encendido (ver "Decisiones abiertas" en
[docs/project-context.md](docs/project-context.md)), el bot puede arrancar
solo al iniciar sesión en Windows, sin abrir ninguna terminal:

1. Guardá el token una sola vez como variable de usuario (no hace falta
   repetirlo nunca más, ni escribirlo en ningún archivo):
   ```powershell
   setx ATLAS_TELEGRAM_TOKEN "el-token-que-te-dio-botfather"
   setx ATLAS_TELEGRAM_CHAT_ID "tu-chat-id"
   ```
2. Registrá la tarea programada (una sola vez):
   ```powershell
   $raiz = "C:\ruta\a\--ATLAS"  # ajustar a tu ruta real
   $action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$raiz\scripts\iniciar_bot.ps1`"" -WorkingDirectory $raiz
   $trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
   $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
   Register-ScheduledTask -TaskName "Atlas - Bot de Telegram" -Action $action -Trigger $trigger -Settings $settings -Force
   ```

Corre oculto (sin ventana); el log queda en `logs/bot.log` (y
`logs/bot.err.log` si algo falla). Sigue dependiendo de que la computadora
esté encendida y con la sesión iniciada — no es un reemplazo de un equipo
dedicado, solo evita tener que abrir una terminal cada vez.

Para desactivarlo: `Unregister-ScheduledTask -TaskName "Atlas - Bot de Telegram" -Confirm:$false`.

La interfaz web se arranca sola de la misma forma, con su propia tarea
(`scripts/iniciar_web.ps1`, log en `logs/web.log`): repetir el paso 2
cambiando `iniciar_bot.ps1` por `iniciar_web.ps1` y el nombre de la tarea por
`"Atlas - Web"`. Recordá que la web no tiene contraseña: queda abierta a
cualquiera en tu wifi mientras la computadora esté prendida. El link para el
celular aparece al principio de `logs/web.log`, y puede cambiar si el router
le da otra IP a la computadora.

### Bot de WhatsApp (opcional, en prueba)

Lo mismo que el bot de Telegram, pero desde WhatsApp: mismos comandos, mismas
preguntas y botones (`src/atlas/whatsapp_bot.py`, sobre la misma conversación
en `src/atlas/conversation.py`). Usa la API oficial de Meta (WhatsApp Cloud
API). **No** usa programas "no oficiales" que conectan tu propio WhatsApp:
Meta puede bloquear tu número personal por eso.

Hay dos diferencias importantes con Telegram:

- **Necesita estar accesible desde internet.** Telegram deja que Atlas vaya a
  buscar los mensajes; WhatsApp no: Meta se los manda a una dirección
  pública (un *webhook*). El bot escucha solo en `127.0.0.1:5001`, separado de
  la web, y se expone con un túnel (por ejemplo Cloudflare Tunnel) que apunte
  **solo a ese puerto**. Todo pedido sin la firma de Meta se rechaza, y solo
  se le responde a tu número.
- **Los avisos siguen llegando por Telegram.** Un recordatorio o el balance
  diario creado desde WhatsApp se guarda para tu chat de Telegram (hace falta
  `ATLAS_TELEGRAM_CHAT_ID`). WhatsApp cobra y pide plantillas aprobadas para
  los mensajes que Atlas mande por su cuenta, fuera de las 24 horas desde tu
  último mensaje; las respuestas a lo que vos escribís no tienen costo.

**Alta (una sola vez, la parte de Meta la hacés vos con tu cuenta):**

1. En <https://developers.facebook.com/> creá una app de tipo "Business" y
   agregale el producto **WhatsApp**. Meta te da un **número de prueba** para
   el bot.
2. En *WhatsApp → API Setup* agregá tu número a la lista de destinatarios
   permitidos y anotá el **Phone number ID** y el **token de acceso**. El token
   temporal vence en 24 horas; para uso diario hace falta uno permanente
   (usuario del sistema en *Business Settings*).
3. En *App settings → Basic* copiá el **App secret**.
4. Guardá todo como variables de usuario (nunca en un archivo del repo):
   ```powershell
   setx ATLAS_WHATSAPP_TOKEN "token-de-meta"
   setx ATLAS_WHATSAPP_PHONE_NUMBER_ID "id-del-numero"
   setx ATLAS_WHATSAPP_APP_SECRET "app-secret"
   setx ATLAS_WHATSAPP_VERIFY_TOKEN "una-frase-que-inventes"
   setx ATLAS_WHATSAPP_ALLOWED_NUMBER "5491112345678"  # tu número, solo dígitos
   ```
5. Arrancá el bot (`python src/atlas/whatsapp_bot.py`) y el túnel hacia
   `http://127.0.0.1:5001`.
6. En *WhatsApp → Configuration → Webhook* poné `https://<tu-tunel>/webhook`,
   el mismo verify token del paso 4, y suscribite al campo **messages**.

**Números de Argentina:** WhatsApp a veces manda tu número con el 9
(`549...`) pero no deja responderle así ("recipient not in allowed list",
error 131030). Si pasa, configurá a qué número responder, tal como figura en
la lista de permitidos de Meta: `setx ATLAS_WHATSAPP_REPLY_TO "54..."`.

## Cómo correr las pruebas

```bash
pip install -r requirements-dev.txt
pytest
```

## Principios de diseño

- Mantener la solución simple.
- No crear módulos innecesarios.
- No agregar dependencias sin razón clara.
- Documentar en español.
- El código puede usar nombres técnicos en inglés cuando sea útil.

## Estructura del proyecto

```text
Atlas/
├── docs/
│   ├── vision.md
│   ├── architecture.md
│   ├── project-context.md
│   ├── decisions/
│   │   └── ADR-0001-modular-architecture.md
│   └── journal/
├── src/
│   └── atlas/
│       ├── __init__.py
│       ├── main.py
│       ├── parsing.py
│       ├── calculations.py
│       ├── formatting.py
│       ├── web.py
│       ├── conversation.py
│       ├── telegram_bot.py
│       ├── whatsapp_bot.py
│       └── templates/
│           ├── index.html
│           └── confirmar_borrado.html
├── scripts/
│   └── iniciar_bot.ps1
├── tests/
│   ├── conftest.py
│   ├── test_main.py
│   ├── test_web.py
│   ├── test_telegram_bot.py
│   └── test_whatsapp_bot.py
├── data/
│   └── .gitkeep
├── AGENTS.md
├── README.md
├── ROADMAP.md
├── CHANGELOG.md
├── requirements.txt
├── requirements-dev.txt
└── .gitignore
```

## Más información

- [ROADMAP.md](ROADMAP.md): estado de los sprints y líneas de crecimiento futuras.
- [CHANGELOG.md](CHANGELOG.md): historial de cambios por versión.
- [docs/project-context.md](docs/project-context.md): contexto completo del proyecto y forma de trabajo.
- [AGENTS.md](AGENTS.md): instrucciones de trabajo para quien (o lo que) contribuya a Atlas.
