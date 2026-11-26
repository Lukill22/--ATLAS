"""Bot de WhatsApp para Atlas (opcional, en prueba).

Deja anotar y consultar Atlas desde WhatsApp, con la API oficial de Meta
(WhatsApp Cloud API). Usa la misma conversación que el bot de Telegram
(`conversation.py`): mismos comandos, mismas preguntas, mismos botones.

Diferencia importante con Telegram: WhatsApp no deja "ir a buscar" los
mensajes. Meta los manda a una dirección de internet (un "webhook"), así que
este programa es un servidor chico que tiene que ser accesible desde afuera
(con un túnel, ver README). Por eso:

- Escucha solo en 127.0.0.1 y en un puerto propio (5001), separado de la
  interfaz web: el túnel expone esto y nada más.
- Rechaza todo pedido que no venga firmado por Meta (cabecera
  X-Hub-Signature-256, con el "app secret").
- Solo le responde al número configurado en ATLAS_WHATSAPP_ALLOWED_NUMBER.
- Si falta alguna configuración, no procesa nada (falla cerrado).

Los recordatorios y el balance diario siguen llegando por Telegram: un
mensaje automático de Atlas por WhatsApp fuera de la ventana de 24 horas
necesita una plantilla aprobada por Meta y puede tener costo.

Variables de entorno (nunca se versionan):
    ATLAS_WHATSAPP_TOKEN            token de acceso de la app de Meta
    ATLAS_WHATSAPP_PHONE_NUMBER_ID  id del número del bot (no es el número)
    ATLAS_WHATSAPP_APP_SECRET       "app secret" de la app, para la firma
    ATLAS_WHATSAPP_VERIFY_TOKEN     texto inventado por vos, para el alta del webhook
    ATLAS_WHATSAPP_ALLOWED_NUMBER   tu número, solo dígitos (ej. 5491112345678)
    ATLAS_WHATSAPP_REPLY_TO         opcional: a qué número responder, si Meta
                                    rechaza responder al número tal como llega
                                    (pasa con números de Argentina, por el 9)
    ATLAS_WHATSAPP_API_VERSION      opcional, por defecto v26.0

Usa Flask (ya lo usa la web) y urllib: ninguna dependencia nueva.
"""

import hashlib
import hmac
import json
import os
import sys
import urllib.error
import urllib.request
from collections import deque
from datetime import datetime
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask import Flask, request  # noqa: E402

from atlas import conversation  # noqa: E402

PORT = 5001

# Límites de WhatsApp: un texto puede tener hasta 4096 caracteres; un
# mensaje con botones, hasta 1024 en el cuerpo, 3 botones y 20 caracteres
# por botón.
_MAX_TEXT = 4096
_MAX_BUTTON_BODY = 1024
_MAX_BUTTONS = 3
_MAX_BUTTON_TITLE = 20

app = Flask(__name__)


def _log(mensaje: str) -> None:
    print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {mensaje}", flush=True)


def _env(nombre: str) -> str:
    return os.environ.get(nombre, "").strip()


def _digits(numero: str) -> str:
    return "".join(c for c in numero if c.isdigit())


def missing_config() -> list[str]:
    """Variables obligatorias que faltan. Con alguna faltante no se procesa nada."""

    obligatorias = [
        "ATLAS_WHATSAPP_TOKEN",
        "ATLAS_WHATSAPP_PHONE_NUMBER_ID",
        "ATLAS_WHATSAPP_APP_SECRET",
        "ATLAS_WHATSAPP_VERIFY_TOKEN",
        "ATLAS_WHATSAPP_ALLOWED_NUMBER",
    ]

    return [nombre for nombre in obligatorias if not _env(nombre)]


def is_authorized(numero: str) -> bool:
    """True solo si el mensaje viene exactamente del número configurado."""

    permitido = _digits(_env("ATLAS_WHATSAPP_ALLOWED_NUMBER"))

    return bool(permitido) and _digits(numero) == permitido


def signature_is_valid(cuerpo: bytes, firma: str | None) -> bool:
    """Comprueba que el pedido lo firmó Meta con el app secret.

    Sin esto, cualquiera que encuentre la dirección del túnel podría mandar
    mensajes falsos "de tu número" y leer o borrar tus registros.
    """

    secreto = _env("ATLAS_WHATSAPP_APP_SECRET")

    if not secreto or not firma or not firma.startswith("sha256="):
        return False

    esperada = hmac.new(secreto.encode("utf-8"), cuerpo, hashlib.sha256).hexdigest()

    # compare_digest tarda lo mismo acierte o no: no da pistas de la firma.
    return hmac.compare_digest(esperada, firma.removeprefix("sha256="))


# --- Mandar mensajes ---------------------------------------------------------


def _reply_to(numero: str) -> str:
    return _digits(_env("ATLAS_WHATSAPP_REPLY_TO")) or numero


def _post(payload: dict) -> None:
    version = _env("ATLAS_WHATSAPP_API_VERSION") or "v26.0"
    url = (
        f"https://graph.facebook.com/{version}/"
        f"{_env('ATLAS_WHATSAPP_PHONE_NUMBER_ID')}/messages"
    )
    pedido = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {_env('ATLAS_WHATSAPP_TOKEN')}",
        },
    )

    try:
        with urllib.request.urlopen(pedido, timeout=15) as respuesta:
            respuesta.read()

    except urllib.error.HTTPError as error:
        # El detalle de Meta (ej. 131030 "número no permitido") está en el
        # cuerpo de la respuesta, no en el código HTTP.
        detalle = error.read().decode("utf-8", errors="replace")[:500]
        _log(f"Atlas: WhatsApp rechazó un mensaje ({error.code}): {detalle}")
        raise


def split_text(texto: str, limite: int = _MAX_TEXT) -> list[str]:
    """Corta un texto largo (ej. un `listar` grande) en partes que entren en
    un mensaje, preferentemente en un salto de línea.
    """

    partes = []

    while len(texto) > limite:
        corte = texto.rfind("\n", 0, limite)

        if corte <= 0:
            corte = limite

        partes.append(texto[:corte])
        texto = texto[corte:].lstrip("\n")

    partes.append(texto)

    return partes


def build_payloads(
    numero: str, texto: str, botones: list[tuple[str, str]] | None = None
) -> list[dict]:
    """Arma los mensajes para la API de WhatsApp (separado de mandarlos,
    para poder probarlo sin internet).
    """

    destino = _reply_to(numero)
    base = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": destino,
    }

    if botones and len(botones) <= _MAX_BUTTONS and len(texto) <= _MAX_BUTTON_BODY:
        return [
            {
                **base,
                "type": "interactive",
                "interactive": {
                    "type": "button",
                    "body": {"text": texto},
                    "action": {
                        "buttons": [
                            {
                                "type": "reply",
                                "reply": {
                                    "id": data,
                                    "title": titulo[:_MAX_BUTTON_TITLE],
                                },
                            }
                            for titulo, data in botones
                        ]
                    },
                },
            }
        ]

    # Sin botones (o si no entran): texto común. Las preguntas también se
    # pueden contestar escribiendo ("si", "no", "gasto", "ingreso"...).
    return [
        {**base, "type": "text", "text": {"body": parte}} for parte in split_text(texto)
    ]


def send_message(
    numero: str, texto: str, botones: list[tuple[str, str]] | None = None
) -> None:
    for payload in build_payloads(numero, texto, botones):
        _post(payload)


def _send(
    numero: str, texto: str, botones: list[tuple[str, str]] | None = None
) -> None:
    # Busca send_message al llamarlo, así las pruebas pueden reemplazarlo.
    send_message(numero, texto, botones)


def _telegram_chat_id() -> int | None:
    """Los avisos automáticos se guardan para el chat de Telegram."""

    try:
        return int(_env("ATLAS_TELEGRAM_CHAT_ID"))

    except ValueError:
        return None


WHATSAPP = conversation.Channel(
    send=_send,
    alert_chat_id=lambda _numero: _telegram_chat_id(),
    alert_note="El aviso te llega por Telegram.",
)


# --- Recibir mensajes --------------------------------------------------------

# Meta puede mandar el mismo mensaje más de una vez (reintenta si no le
# contestamos rápido). Se recuerdan los últimos ids para no guardar dos veces.
_seen_message_ids: deque[str] = deque(maxlen=500)
_unauthorized_logged: set[str] = set()


def _log_unauthorized(numero: str) -> None:
    if numero in _unauthorized_logged:
        return

    _unauthorized_logged.add(numero)
    _log(
        f"Atlas: ignoré un mensaje de WhatsApp del número {numero}, que no está "
        "autorizado. Si es tu número, configurá "
        f"ATLAS_WHATSAPP_ALLOWED_NUMBER={numero} y reiniciá."
    )


def handle_message(mensaje: dict) -> None:
    """Procesa un mensaje de WhatsApp, solo si viene del número autorizado."""

    numero = mensaje.get("from", "")
    mensaje_id = mensaje.get("id")

    if mensaje_id is not None:
        if mensaje_id in _seen_message_ids:
            return

        _seen_message_ids.append(mensaje_id)

    if not is_authorized(numero):
        _log_unauthorized(numero)
        return

    tipo = mensaje.get("type")

    if tipo == "text":
        conversation.process_text(
            WHATSAPP, numero, mensaje.get("text", {}).get("body", "")
        )

    elif tipo == "interactive":
        respuesta = mensaje.get("interactive", {}).get("button_reply", {})

        if "id" in respuesta:
            conversation.process_button(WHATSAPP, numero, respuesta["id"])

    else:
        # Audios, fotos, stickers... Atlas todavía solo entiende texto.
        WHATSAPP.send(numero, "Por ahora solo entiendo mensajes de texto.")


def messages_in(payload: dict) -> list[dict]:
    """Saca los mensajes de un aviso de Meta. Los avisos de estado
    (entregado, leído) no traen mensajes y se ignoran.
    """

    mensajes = []

    for entrada in payload.get("entry", []):
        for cambio in entrada.get("changes", []):
            mensajes.extend(cambio.get("value", {}).get("messages", []))

    return mensajes


@app.get("/webhook")
def verify_webhook():
    """Alta del webhook: Meta pregunta una vez, con el verify token, si
    esta dirección es nuestra, y espera que le devolvamos el "challenge".
    """

    token = _env("ATLAS_WHATSAPP_VERIFY_TOKEN")
    recibido = request.args.get("hub.verify_token", "")

    if (
        token
        and request.args.get("hub.mode") == "subscribe"
        and hmac.compare_digest(token, recibido)
    ):
        return request.args.get("hub.challenge", ""), 200

    return "Forbidden", 403


@app.post("/webhook")
def receive_webhook():
    if missing_config():
        return "Not configured", 503

    cuerpo = request.get_data()

    if not signature_is_valid(cuerpo, request.headers.get("X-Hub-Signature-256")):
        _log("Atlas: rechacé un pedido al webhook sin firma válida de Meta.")
        return "Forbidden", 403

    try:
        payload = json.loads(cuerpo)

    except ValueError:
        return "Bad Request", 400

    for mensaje in messages_in(payload):
        try:
            handle_message(mensaje)

        except Exception as error:  # noqa: BLE001 - no tirar abajo el bot
            _log(f"Atlas: error procesando un mensaje de WhatsApp ({error}); sigo.")

    # Siempre 200 a un pedido válido: si no, Meta reintenta y repite mensajes.
    return "OK", 200


def run() -> None:
    faltan = missing_config()

    if faltan:
        _log(
            "Atlas: faltan variables de WhatsApp: "
            + ", ".join(faltan)
            + ". Hasta configurarlas el bot no va a procesar ningún mensaje."
        )

    _log(f"Atlas: bot de WhatsApp escuchando en http://127.0.0.1:{PORT}/webhook")
    # threaded=False: un mensaje a la vez, igual que el bot de Telegram.
    # Así dos mensajes juntos no escriben el archivo de datos al mismo tiempo.
    app.run(host="127.0.0.1", port=PORT, debug=False, threaded=False)


if __name__ == "__main__":
    run()
