"""Pruebas del bot de WhatsApp.

No hablan con Meta: reemplazan send_message (o _post) y arman a mano los
pedidos que Meta mandaría al webhook, firmados con un secreto de prueba.
"""

import hashlib
import hmac
import json
from unittest.mock import patch

import pytest
from conftest import archivo_temporal

import atlas.whatsapp_bot as wa
from atlas import conversation
from atlas.main import load_entries, save_entry

NUMERO = "5491112345678"
SECRETO = "secreto-de-prueba"

CONFIG = {
    "ATLAS_WHATSAPP_TOKEN": "token-falso",
    "ATLAS_WHATSAPP_PHONE_NUMBER_ID": "123456",
    "ATLAS_WHATSAPP_APP_SECRET": SECRETO,
    "ATLAS_WHATSAPP_VERIFY_TOKEN": "verificame",
    "ATLAS_WHATSAPP_ALLOWED_NUMBER": NUMERO,
    "ATLAS_TELEGRAM_CHAT_ID": "999",
}


@pytest.fixture(autouse=True)
def _estado_limpio(monkeypatch):
    for nombre, valor in CONFIG.items():
        monkeypatch.setenv(nombre, valor)

    monkeypatch.delenv("ATLAS_WHATSAPP_REPLY_TO", raising=False)
    conversation._pending_typo_by_chat.clear()
    conversation._pending_amount_by_chat.clear()
    wa._seen_message_ids.clear()
    wa._unauthorized_logged.clear()
    yield
    conversation._pending_typo_by_chat.clear()
    conversation._pending_amount_by_chat.clear()


def _mensaje(texto, numero=NUMERO, mensaje_id="wamid.1"):
    return {"from": numero, "id": mensaje_id, "type": "text", "text": {"body": texto}}


def _boton(data, numero=NUMERO, mensaje_id="wamid.b1"):
    return {
        "from": numero,
        "id": mensaje_id,
        "type": "interactive",
        "interactive": {
            "type": "button_reply",
            "button_reply": {"id": data, "title": "x"},
        },
    }


def _aviso_de_meta(*mensajes):
    return {
        "object": "whatsapp_business_account",
        "entry": [
            {"changes": [{"field": "messages", "value": {"messages": list(mensajes)}}]}
        ],
    }


def _firmar(cuerpo: bytes, secreto: str = SECRETO) -> str:
    return "sha256=" + hmac.new(secreto.encode(), cuerpo, hashlib.sha256).hexdigest()


def _post_webhook(cliente, payload, firma=None):
    cuerpo = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}

    if firma is not False:
        headers["X-Hub-Signature-256"] = firma or _firmar(cuerpo)

    return cliente.post("/webhook", data=cuerpo, headers=headers)


class TestCaptura:
    def test_gasto_se_guarda_y_responde(self):
        with archivo_temporal(), patch.object(wa, "send_message") as enviar:
            wa.handle_message(_mensaje("gasto: 15000 nafta"))

            assert load_entries()[0]["type"] == "gasto"
            assert "Guardado como gasto" in enviar.call_args[0][1]

    def test_palabra_conocida_sin_prefijo_se_guarda_como_gasto(self):
        with archivo_temporal(), patch.object(wa, "send_message"):
            save_entry("gasto", "gasto: 5000 comida")
            wa.handle_message(_mensaje("comida 7000"))

            assert [e["type"] for e in load_entries()] == ["gasto", "gasto"]

    def test_comando_ayuda(self):
        with archivo_temporal(), patch.object(wa, "send_message") as enviar:
            wa.handle_message(_mensaje("ayuda"))

            assert load_entries() == []
            assert "Comandos disponibles" in enviar.call_args[0][1]

    def test_mensaje_repetido_por_meta_se_guarda_una_sola_vez(self):
        with archivo_temporal(), patch.object(wa, "send_message"):
            wa.handle_message(_mensaje("gasto: 100 cafe", mensaje_id="wamid.X"))
            wa.handle_message(_mensaje("gasto: 100 cafe", mensaje_id="wamid.X"))

            assert len(load_entries()) == 1

    def test_audio_o_foto_avisa_que_solo_entiende_texto(self):
        with archivo_temporal(), patch.object(wa, "send_message") as enviar:
            wa.handle_message({"from": NUMERO, "id": "wamid.a", "type": "audio"})

            assert load_entries() == []
            assert "solo entiendo mensajes de texto" in enviar.call_args[0][1]


class TestPreguntasConBotones:
    def test_palabra_desconocida_pregunta_y_el_boton_la_guarda(self):
        with archivo_temporal(), patch.object(wa, "send_message") as enviar:
            wa.handle_message(_mensaje("tarjeta 57000"))

            assert load_entries() == []
            assert enviar.call_args[0][2] == [
                ("Gasto", "tipo_gasto"),
                ("Ingreso", "tipo_ingreso"),
                ("Es una nota", "tipo_nota"),
            ]

            wa.handle_message(_boton("tipo_gasto"))

            assert load_entries()[0]["type"] == "gasto"

    def test_contestar_escribiendo_tambien_funciona(self):
        with archivo_temporal(), patch.object(wa, "send_message"):
            wa.handle_message(_mensaje("tarjeta 57000", mensaje_id="wamid.1"))
            wa.handle_message(_mensaje("ingreso", mensaje_id="wamid.2"))

            assert load_entries()[0]["type"] == "ingreso"

    def test_borrar_pide_confirmacion_y_el_boton_borra(self):
        with archivo_temporal(), patch.object(wa, "send_message") as enviar:
            entry = save_entry("nota", "algo")
            wa.handle_message(_mensaje(f"borrar {entry['id']}"))

            assert len(load_entries()) == 1
            assert enviar.call_args[0][2][0] == (
                "Sí, borrar",
                f"borrar_si:{entry['id']}",
            )

            wa.handle_message(_boton(f"borrar_si:{entry['id']}"))

            assert load_entries() == []

    def test_boton_de_pregunta_vencida_avisa(self):
        with archivo_temporal(), patch.object(wa, "send_message") as enviar:
            wa.handle_message(_boton("tipo_gasto"))

            assert "ya no está vigente" in enviar.call_args[0][1]


class TestAvisosVanPorTelegram:
    def test_recordatorio_guarda_el_chat_de_telegram_y_lo_aclara(self):
        with archivo_temporal(), patch.object(wa, "send_message") as enviar:
            wa.handle_message(_mensaje("recordatorio: 19/10 08:00 sacar la basura"))

            assert load_entries()[0]["chat_id"] == 999
            assert "Telegram" in enviar.call_args[0][1]

    def test_un_gasto_no_menciona_telegram(self):
        with archivo_temporal(), patch.object(wa, "send_message") as enviar:
            wa.handle_message(_mensaje("gasto: 100 cafe"))

            assert "Telegram" not in enviar.call_args[0][1]


class TestSeguridad:
    def test_otro_numero_se_ignora_sin_responder(self):
        with archivo_temporal(), patch.object(wa, "send_message") as enviar:
            wa.handle_message(_mensaje("listar", numero="5491100000000"))

            enviar.assert_not_called()
            assert load_entries() == []

    def test_sin_numero_configurado_no_le_responde_a_nadie(self, monkeypatch):
        monkeypatch.delenv("ATLAS_WHATSAPP_ALLOWED_NUMBER")

        with archivo_temporal(), patch.object(wa, "send_message") as enviar:
            wa.handle_message(_mensaje("gasto: 100 cafe"))

            enviar.assert_not_called()

    def test_el_aviso_de_otro_numero_no_muestra_el_contenido(self, capsys):
        with archivo_temporal(), patch.object(wa, "send_message"):
            wa.handle_message(_mensaje("secreto 123", numero="111", mensaje_id="a"))
            wa.handle_message(_mensaje("secreto 123", numero="111", mensaje_id="b"))

        salida = capsys.readouterr().out
        assert "111" in salida
        assert "secreto" not in salida
        assert salida.count("no está autorizado") == 1

    def test_firma_valida(self):
        assert wa.signature_is_valid(b"hola", _firmar(b"hola"))

    def test_firma_con_otro_secreto_no_vale(self):
        assert not wa.signature_is_valid(b"hola", _firmar(b"hola", "otro"))

    def test_sin_firma_no_vale(self):
        assert not wa.signature_is_valid(b"hola", None)

    def test_sin_app_secret_nada_vale(self, monkeypatch):
        monkeypatch.delenv("ATLAS_WHATSAPP_APP_SECRET")

        assert not wa.signature_is_valid(b"hola", _firmar(b"hola"))


class TestWebhook:
    @pytest.fixture
    def cliente(self):
        return wa.app.test_client()

    def test_alta_con_el_verify_token_correcto_devuelve_el_challenge(self, cliente):
        r = cliente.get(
            "/webhook?hub.mode=subscribe&hub.verify_token=verificame&hub.challenge=42"
        )

        assert r.status_code == 200
        assert r.data == b"42"

    def test_alta_con_otro_token_se_rechaza(self, cliente):
        r = cliente.get(
            "/webhook?hub.mode=subscribe&hub.verify_token=no&hub.challenge=42"
        )

        assert r.status_code == 403

    def test_mensaje_firmado_se_procesa(self, cliente):
        with archivo_temporal(), patch.object(wa, "send_message"):
            r = _post_webhook(cliente, _aviso_de_meta(_mensaje("gasto: 2500 pan")))

            assert r.status_code == 200
            assert load_entries()[0]["type"] == "gasto"

    def test_mensaje_sin_firma_se_rechaza_sin_guardar(self, cliente):
        with archivo_temporal(), patch.object(wa, "send_message"):
            r = _post_webhook(
                cliente, _aviso_de_meta(_mensaje("gasto: 2500 pan")), firma=False
            )

            assert r.status_code == 403
            assert load_entries() == []

    def test_mensaje_con_firma_falsa_se_rechaza(self, cliente):
        with archivo_temporal(), patch.object(wa, "send_message"):
            r = _post_webhook(
                cliente,
                _aviso_de_meta(_mensaje("borrar 1")),
                firma="sha256=" + "0" * 64,
            )

            assert r.status_code == 403

    def test_aviso_de_estado_sin_mensajes_responde_ok(self, cliente):
        with archivo_temporal(), patch.object(wa, "send_message") as enviar:
            payload = {
                "entry": [{"changes": [{"value": {"statuses": [{"status": "read"}]}}]}]
            }
            r = _post_webhook(cliente, payload)

            assert r.status_code == 200
            enviar.assert_not_called()

    def test_sin_configurar_no_procesa_nada(self, cliente, monkeypatch):
        monkeypatch.delenv("ATLAS_WHATSAPP_TOKEN")

        with archivo_temporal(), patch.object(wa, "send_message"):
            r = _post_webhook(cliente, _aviso_de_meta(_mensaje("gasto: 2500 pan")))

            assert r.status_code == 503
            assert load_entries() == []

    def test_un_error_mandando_la_respuesta_no_tira_abajo_el_webhook(self, cliente):
        with archivo_temporal(), patch.object(
            wa, "send_message", side_effect=OSError("red")
        ):
            r = _post_webhook(cliente, _aviso_de_meta(_mensaje("gasto: 2500 pan")))

            assert r.status_code == 200
            assert len(load_entries()) == 1


class TestArmarMensajes:
    def test_texto_comun(self):
        [p] = wa.build_payloads(NUMERO, "hola")

        assert p["to"] == NUMERO
        assert p["type"] == "text"
        assert p["text"]["body"] == "hola"

    def test_con_botones_usa_mensaje_interactivo(self):
        [p] = wa.build_payloads(
            NUMERO, "¿Seguro?", [("Sí", "typo_si"), ("No", "typo_no")]
        )

        botones = p["interactive"]["action"]["buttons"]
        assert p["type"] == "interactive"
        assert botones[0] == {
            "type": "reply",
            "reply": {"id": "typo_si", "title": "Sí"},
        }

    def test_titulo_de_boton_largo_se_recorta_a_20(self):
        [p] = wa.build_payloads(NUMERO, "x", [("a" * 30, "id")])

        assert len(p["interactive"]["action"]["buttons"][0]["reply"]["title"]) == 20

    def test_texto_largo_se_divide_en_varios_mensajes(self):
        texto = "\n".join(f"#{i} gasto de prueba" for i in range(500))
        partes = wa.build_payloads(NUMERO, texto)

        assert len(partes) > 1
        assert all(len(p["text"]["body"]) <= 4096 for p in partes)
        assert "\n".join(p["text"]["body"] for p in partes) == texto

    def test_reply_to_cambia_el_destino(self, monkeypatch):
        monkeypatch.setenv("ATLAS_WHATSAPP_REPLY_TO", "541112345678")

        [p] = wa.build_payloads(NUMERO, "hola")

        assert p["to"] == "541112345678"

    def test_send_message_manda_cada_parte_a_la_api(self):
        with patch.object(wa, "_post") as post:
            wa.send_message(NUMERO, "hola")

            assert post.call_args[0][0]["text"]["body"] == "hola"
