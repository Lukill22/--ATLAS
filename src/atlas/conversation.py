"""Conversación de Atlas por chat, compartida entre Telegram y WhatsApp.

Hasta el bot de WhatsApp, esta lógica vivía en `telegram_bot.py`: qué hacer
con un mensaje (comando, captura, pregunta "¿Quisiste escribir...?",
"¿Es gasto o ingreso?", confirmación de borrado) y con el toque de un botón.
Nada de eso depende de Telegram, así que se movió acá para que los dos bots
la reusen en vez de copiarla.

Lo único que cambia entre una app y otra es cómo se manda un mensaje y a
qué chat avisar los recordatorios. Eso lo describe un `Channel`.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from atlas.main import (
    build_corrected_text,
    delete_entry,
    detect_entry_type,
    detect_probable_typo,
    find_entry,
    format_entry_summary,
    format_saved_message,
    handle_command,
    infer_amount_type,
    parse_untyped_amount,
    save_entry,
)

# Tipos que avisan solos más tarde (y por eso guardan a qué chat avisar).
_ALERT_TYPES = {"recordatorio", "balance_diario"}


def _same_chat(chat_id: Any) -> Any:
    return chat_id


@dataclass
class Channel:
    """Lo que la conversación necesita saber de cada app de mensajería.

    send(chat_id, texto, botones=None): manda un mensaje. botones es una
        lista de (texto_del_boton, id), y cada app los dibuja a su manera.
    alert_chat_id(chat_id): a qué chat guardar los avisos automáticos
        (recordatorios, balance diario). En Telegram es el mismo chat; en
        WhatsApp es el chat de Telegram, porque los avisos siguen ahí.
    alert_note: texto que se agrega al confirmar un aviso, para que quede
        claro por dónde va a llegar.
    """

    send: Callable[..., None]
    alert_chat_id: Callable[[Any], Any] = _same_chat
    alert_note: str = ""


# Preguntas pendientes por chat. Viven en memoria mientras el bot corre,
# igual que pending_typo en el loop de la terminal. Los ids de Telegram son
# números y los de WhatsApp textos, así que no se pisan entre sí. Lo último
# de cada pregunta es cuándo se mandó el mensaje original (None = ahora):
# el registro lleva esa fecha, no la de la respuesta.
_pending_typo_by_chat: dict[Any, tuple[str, str, datetime | None]] = {}

# Montos sin prefijo con palabras que Atlas todavía no conoce ("tarjeta
# 57000"): se pregunta una vez si es gasto, ingreso o nota, y desde ahí
# infer_amount_type ya lo reconoce solo.
_pending_amount_by_chat: dict[Any, tuple[str, datetime | None]] = {}

_AMOUNT_TYPE_ANSWERS = {"gasto": "gasto", "ingreso": "ingreso", "nota": "nota"}


def _guardar_y_avisar(
    channel: Channel,
    chat_id: Any,
    entry_type: str,
    texto: str,
    momento: datetime | None = None,
) -> None:
    try:
        # chat_id siempre se guarda, aunque solo lo usen "recordatorio" y
        # "balance_diario": son los únicos tipos que necesitan saber a
        # quién avisarle después.
        entry = save_entry(
            entry_type,
            texto,
            chat_id=channel.alert_chat_id(chat_id),
            momento=momento,
        )

        if entry_type == "balance_diario":
            mensaje = (
                f"Listo, te mando el balance todos los días a las {entry['hora']}."
            )
        else:
            mensaje = format_saved_message(entry_type, entry)

            # Mensaje de otro día (la compu estaba apagada): se avisa con
            # qué fecha quedó.
            if momento is not None and momento.date() < datetime.now().date():
                mensaje = f"{mensaje} Con fecha {momento:%d/%m}, cuando lo mandaste."

        if entry_type in _ALERT_TYPES and channel.alert_note:
            mensaje = f"{mensaje} {channel.alert_note}"

        channel.send(chat_id, mensaje)

    except ValueError as error:
        channel.send(chat_id, str(error))


def _guardar_como(
    channel: Channel,
    chat_id: Any,
    tipo: str,
    texto: str,
    momento: datetime | None = None,
) -> None:
    """Guarda un texto sin prefijo como gasto, ingreso o nota."""

    if tipo == "nota":
        _guardar_y_avisar(channel, chat_id, "nota", texto, momento)
    else:
        _guardar_y_avisar(channel, chat_id, tipo, f"{tipo}: {texto}", momento)


def _preguntar_borrado(channel: Channel, chat_id: Any, entry_id: int) -> None:
    entry = find_entry(entry_id)

    if entry is None:
        channel.send(chat_id, f"No encontré ningún registro con id #{entry_id}.")
        return

    channel.send(
        chat_id,
        f"¿Borrar #{entry_id} — {format_entry_summary(entry)}?",
        botones=[("Sí, borrar", f"borrar_si:{entry_id}"), ("Cancelar", "borrar_no")],
    )


def process_text(
    channel: Channel, chat_id: Any, texto: str, momento: datetime | None = None
) -> None:
    """Procesa un mensaje de texto: resuelve una confirmación pendiente,
    ejecuta un comando, o lo trata como una captura nueva.

    momento: cuándo se mandó el mensaje (None = ahora).
    """

    texto = texto.strip()

    if not texto:
        return

    if texto == "/start":
        # Telegram manda esto solo, la primera vez que se abre el chat con
        # el bot. No es algo que el usuario quiso anotar.
        channel.send(
            chat_id,
            '¡Hola! Soy Atlas. Escribime algo como "gasto: 15000 nafta" '
            'o "tarea: comprar pan", o mandá "ayuda" para ver todos los '
            "comandos.",
        )
        return

    if chat_id in _pending_typo_by_chat:
        original, corregido, enviado = _pending_typo_by_chat.pop(chat_id)

        if texto.lower() in {"si", "sí", "s"}:
            _guardar_y_avisar(
                channel, chat_id, detect_entry_type(corregido), corregido, enviado
            )
            return

        if texto.lower() in {"no", "n"}:
            _guardar_y_avisar(channel, chat_id, "nota", original, enviado)
            return

        # Cualquier otra cosa es un mensaje nuevo, no una respuesta. Antes
        # se guardaba el original como nota y este mensaje se perdía sin
        # aviso; caso real: en vez de contestar, se reescribe bien el gasto.
        channel.send(chat_id, f'No guardé "{original}" (quedó sin respuesta).')

    if chat_id in _pending_amount_by_chat:
        original, enviado = _pending_amount_by_chat.pop(chat_id)
        tipo = _AMOUNT_TYPE_ANSWERS.get(texto.lower())

        if tipo is not None:
            _guardar_como(channel, chat_id, tipo, original, enviado)
            return

        # Igual que con la pregunta de arriba: es un mensaje nuevo.
        channel.send(chat_id, f'No guardé "{original}" (quedó sin respuesta).')

    resultado = handle_command(texto)

    if resultado is not None:
        if "redirect_borrar" in resultado:
            _preguntar_borrado(channel, chat_id, resultado["redirect_borrar"])
        else:
            channel.send(chat_id, resultado["respuesta"])

        return

    entry_type = detect_entry_type(texto)

    if entry_type == "nota":
        formato_sugerido = detect_probable_typo(texto)

        if formato_sugerido is not None:
            corregido = build_corrected_text(texto, formato_sugerido)
            _pending_typo_by_chat[chat_id] = (texto, corregido, momento)
            channel.send(
                chat_id,
                f'¿Quisiste escribir "{corregido}"?',
                botones=[("Sí", "typo_si"), ("No, es una nota", "typo_no")],
            )
            return

        tipo_inferido = infer_amount_type(texto)

        if tipo_inferido is not None:
            _guardar_como(channel, chat_id, tipo_inferido, texto, momento)
            return

        if parse_untyped_amount(texto) is not None:
            _pending_amount_by_chat[chat_id] = (texto, momento)
            channel.send(
                chat_id,
                f'¿"{texto}" es un gasto o un ingreso?',
                botones=[
                    ("Gasto", "tipo_gasto"),
                    ("Ingreso", "tipo_ingreso"),
                    ("Es una nota", "tipo_nota"),
                ],
            )
            return

    _guardar_y_avisar(channel, chat_id, entry_type, texto, momento)


def process_button(channel: Channel, chat_id: Any, data: str) -> None:
    """Procesa el toque de un botón, identificado por su id (data)."""

    pregunta_vencida = (
        data in {"typo_si", "typo_no"} and chat_id not in _pending_typo_by_chat
    ) or (data.startswith("tipo_") and chat_id not in _pending_amount_by_chat)

    if pregunta_vencida:
        # Las preguntas viven en memoria: si el bot se reinició en el medio,
        # o ya se respondió, no hay nada que guardar. Antes no pasaba nada y
        # no avisaba.
        channel.send(
            chat_id, "Esa pregunta ya no está vigente. Mandá el mensaje de nuevo."
        )
        return

    if data.startswith("tipo_"):
        texto, enviado = _pending_amount_by_chat.pop(chat_id)
        _guardar_como(channel, chat_id, data.removeprefix("tipo_"), texto, enviado)
        return

    if data == "typo_si":
        _original, corregido, enviado = _pending_typo_by_chat.pop(chat_id)
        _guardar_y_avisar(
            channel, chat_id, detect_entry_type(corregido), corregido, enviado
        )
        return

    if data == "typo_no":
        original, _corregido, enviado = _pending_typo_by_chat.pop(chat_id)
        _guardar_y_avisar(channel, chat_id, "nota", original, enviado)
        return

    if data.startswith("borrar_si:"):
        entry_id = int(data.split(":", 1)[1])

        if delete_entry(entry_id):
            channel.send(chat_id, f"Borré el registro #{entry_id}.")
        else:
            channel.send(chat_id, f"El registro #{entry_id} ya no existía.")
        return

    if data == "borrar_no":
        channel.send(chat_id, "Borrado cancelado.")
