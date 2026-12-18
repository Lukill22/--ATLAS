"""Pruebas de las rutas de la interfaz web (src/atlas/web.py).

Usan el test client de Flask (no levantan un servidor real) y el mismo
archivo_temporal() de conftest.py, así nunca tocan data/entries.jsonl ni
data/memory.json reales.
"""

from datetime import date, timedelta

from conftest import archivo_temporal

from atlas.main import load_entries, save_entry
from atlas.web import app


def cliente():
    app.testing = True
    return app.test_client()


class TestIndex:
    def test_pagina_principal_carga(self):
        with archivo_temporal():
            respuesta = cliente().get("/")

            assert respuesta.status_code == 200
            assert b"Atlas" in respuesta.data

    def test_muestra_un_registro_guardado(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})

            respuesta = cliente().get("/")

            assert b"pan" in respuesta.data
            assert "$5.000".encode("utf-8") in respuesta.data

    def test_tarjeta_de_gasto_no_repite_el_tipo_entre_corchetes(self):
        # Rediseño a pedido: dentro de la pestaña Gastos, repetir
        # "[gasto]" en cada tarjeta era redundante.
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})

            html = cliente().get("/").data.decode("utf-8")

            assert "[gasto]" not in html
            # Desde Sprint 26: monto con signo en la lista de Movimientos.
            assert '<div class="mov-monto">−$5.000</div>' in html

    def test_tarjeta_de_gasto_tiene_boton_para_editar_categoria(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})
            entry_id = load_entries()[0]["id"]

            html = cliente().get("/").data.decode("utf-8")

            assert f'action="/categoria/{entry_id}"' in html
            assert "<summary>Categoría</summary>" in html

    def test_el_select_de_categoria_incluye_las_que_ya_existen(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 nafta #auto"})
            cliente().post("/agregar", data={"texto": "gasto: 2000 pan"})

            html = cliente().get("/").data.decode("utf-8")

            assert '<option value="auto"' in html

    def test_el_resumen_incluye_el_balance_de_toda_la_vida(self):
        # balance_hoy/balance_mes ya existían y no muestran un ingreso
        # viejo; el chip "Siempre" (balance_total) sí, porque no filtra
        # por fecha.
        with archivo_temporal() as ruta:
            ruta.write_text(
                '{"id": 1, "created_at": "2020-01-01T10:00:00", "type": '
                '"ingreso", "amount": 100000, "text": "ingreso: 100000 uber"}\n',
                encoding="utf-8",
            )

            respuesta = cliente().get("/")

            assert b"Siempre" in respuesta.data
            assert "$100.000".encode("utf-8") in respuesta.data

    def test_el_resumen_incluye_el_balance_de_la_semana(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "ingreso: 100000 uber"})

            respuesta = cliente().get("/")

            assert b"Esta semana" in respuesta.data
            assert "$100.000".encode("utf-8") in respuesta.data

    def test_muestra_gastos_por_categoria(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 nafta #auto"})
            cliente().post("/agregar", data={"texto": "gasto: 2000 pan"})

            html = cliente().get("/").data.decode("utf-8")

            assert "Gastos por categoría" in html
            assert "auto" in html
            assert "Sin categoría" in html
            assert "$5.000" in html
            assert "$2.000" in html

    def test_muestra_ingresos_por_categoria(self):
        with archivo_temporal():
            cliente().post(
                "/agregar", data={"texto": "ingreso: 100000 uber #freelance"}
            )

            html = cliente().get("/").data.decode("utf-8")

            assert "Ingresos por categoría" in html
            assert "freelance" in html
            assert "$100.000" in html

    def test_sin_gastos_muestra_mensaje_vacio(self):
        with archivo_temporal():
            html = cliente().get("/").data.decode("utf-8")

            assert "Todavía no hay gastos." in html

    def test_la_misma_categoria_no_cambia_de_color_entre_gasto_e_ingreso(self):
        # "auto" en gastos y "freelance" en ingresos son categorías de
        # grupos separados (group_by_category se llama por tipo), así que
        # cada una arranca el orden alfabético de su propio grupo y puede
        # coincidir en color sin que sea un error.
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 nafta #auto"})
            cliente().post("/agregar", data={"texto": "gasto: 1000 pan #comida"})

            html = cliente().get("/").data.decode("utf-8")

            # "auto" va antes que "comida" alfabéticamente: le toca el
            # primer color de la paleta, "comida" el segundo.
            assert "#2a78d6" in html
            assert "#eb6834" in html

    def test_las_secciones_estan_divididas_por_tipo(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "tarea: comprar arroz"})
            cliente().post("/agregar", data={"texto": "idea: mejorar atlas"})

            html = cliente().get("/notas").data.decode("utf-8")

            # Cada registro aparece dentro del panel de pestaña de su
            # propio tipo, no en el de otro tipo. Se busca el div real
            # (class="tab-panel panel-X"), no la regla de CSS del mismo
            # nombre que aparece antes, en el <style>.
            panel_tarea = html.split('class="tab-panel panel-tarea"')[1].split(
                'class="tab-panel panel-idea"'
            )[0]
            panel_idea = html.split('class="tab-panel panel-idea"')[1].split(
                'class="tab-panel panel-nota"'
            )[0]

            assert "comprar arroz" in panel_tarea
            assert "mejorar atlas" not in panel_tarea
            assert "mejorar atlas" in panel_idea
            assert "comprar arroz" not in panel_idea

    def test_los_registros_de_una_pestana_aparecen_colapsados(self):
        # Pedido explícito (para Notas): no mostrar las descripciones
        # directamente al entrar a una pestaña, solo al desplegar "Ver
        # registros". En Finanzas lo reemplazó otro pedido (Sprint 26):
        # Movimientos siempre visible.
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "nota: llamar al banco"})

            html = cliente().get("/notas").data.decode("utf-8")

            assert '<details class="lista-registros">' in html
            assert "<summary>Ver registros</summary>" in html
            assert "llamar al banco" in html

    def test_en_finanzas_los_movimientos_arrancan_plegados(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})

            html = cliente().get("/").data.decode("utf-8")

            assert '<details class="movimientos" id="registros">' in html
            # Cerrado igual se ve cuántos hay y el último.
            assert "1 · último: pan" in html

    def test_el_tablero_es_solo_de_finanzas(self):
        with archivo_temporal():
            finanzas = cliente().get("/").data.decode("utf-8")
            notas = cliente().get("/notas").data.decode("utf-8")

            # Orden del celular: números, centro (tortas y pagos), movimientos.
            assert (
                finanzas.index('<div class="tablero">')
                < finanzas.index('<div class="resumen">')
                < finanzas.index('<div class="tablero-centro">')
                < finanzas.index('id="pagos"')
                < finanzas.index('<details class="movimientos"')
            )
            assert '<div class="tablero">' not in notas
            for html in (finanzas, notas):
                assert html.count("<div") == html.count("</div>")

    def test_movimientos_se_abre_al_volver_con_una_pestana(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})

            html = cliente().get("/?tab=gasto").data.decode("utf-8")

            assert '<details class="movimientos" id="registros" open>' in html

    def test_recordatorios_y_balance_diario_tienen_su_propia_pestana(self):
        # Bug real: estos dos tipos se podían crear y listar (con "listar
        # recordatorios" en el composer), pero no aparecían en ninguna
        # pestaña del panel principal — quedaban invisibles ahí.
        with archivo_temporal():
            cliente().post(
                "/agregar",
                data={"texto": "recordatorio: 19/10 08:00 sacar la basura"},
            )
            cliente().post("/agregar", data={"texto": "balance diario: 23:00"})

            html = cliente().get("/notas").data.decode("utf-8")

            assert 'class="tab-panel panel-recordatorio"' in html
            assert 'class="tab-panel panel-balance_diario"' in html

            panel_recordatorio = html.split('class="tab-panel panel-recordatorio"')[
                1
            ].split('class="tab-panel panel-balance_diario"')[0]

            assert "sacar la basura" in panel_recordatorio
            assert "23:00" not in panel_recordatorio

    def test_filtro_por_periodo(self):
        with archivo_temporal() as ruta:
            ruta.write_text(
                '{"id": 1, "created_at": "2020-01-01T10:00:00", "type": '
                '"tarea", "text": "tarea: vieja"}\n',
                encoding="utf-8",
            )
            cliente().post("/agregar", data={"texto": "tarea: de hoy"})

            respuesta = cliente().get("/?periodo=hoy")

            assert b"de hoy" in respuesta.data
            assert b"vieja" not in respuesta.data

    def test_no_rompe_con_una_tarea_vieja_sin_id(self):
        # Bug real: entradas guardadas antes de que existiera el id (de
        # cuando se guardaba solo con append, sin pasar por save_entry
        # actual) rompían la página entera con un 500 al intentar armar el
        # botón "Hecha" con un id inexistente.
        with archivo_temporal() as ruta:
            ruta.write_text(
                '{"created_at": "2026-10-11T17:57:11", "type": "tarea", '
                '"text": "tarea: tomar mates"}\n',
                encoding="utf-8",
            )

            respuesta = cliente().get("/notas")

            assert respuesta.status_code == 200
            assert b"tomar mates" in respuesta.data
            assert b"Hecha" not in respuesta.data


class TestAgregar:
    def test_guarda_un_gasto_valido(self):
        with archivo_temporal():
            respuesta = cliente().post(
                "/agregar", data={"texto": "gasto: 5000 pan"}, follow_redirects=True
            )

            assert respuesta.status_code == 200
            assert len(load_entries()) == 1
            assert load_entries()[0]["amount"] == 5000

    def test_guarda_un_gasto_con_la_descripcion_antes_del_monto(self):
        with archivo_temporal():
            respuesta = cliente().post(
                "/agregar", data={"texto": "gasto: nafta 5000"}, follow_redirects=True
            )

            assert respuesta.status_code == 200
            assert load_entries()[0]["amount"] == 5000
            assert load_entries()[0]["description"] == "nafta"

    def test_guarda_un_gasto_con_categoria_y_se_ve_en_el_listado(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 nafta #auto"})

            assert load_entries()[0]["categoria"] == "auto"

            html = cliente().get("/").data.decode("utf-8")
            # La categoría se muestra como pastilla de color, con el
            # nombre solo (sin el "#" de la captura).
            assert 'class="pastilla"' in html
            assert ">auto</span>" in html

    def test_gasto_invalido_no_guarda_nada_y_muestra_error(self):
        with archivo_temporal():
            respuesta = cliente().post(
                "/agregar", data={"texto": "gasto: abc nafta"}, follow_redirects=True
            )

            assert load_entries() == []
            assert b"No pude detectar el monto" in respuesta.data

    def test_texto_vacio_no_guarda_nada(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "   "})

            assert load_entries() == []

    def test_probable_typo_no_guarda_nada_todavia_y_pregunta(self):
        with archivo_temporal():
            respuesta = cliente().post("/agregar", data={"texto": "gasto 5000 pan"})

            assert load_entries() == []
            assert b"gasto: 5000 pan" in respuesta.data

    def test_texto_sin_relacion_se_guarda_directo_como_nota(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "se me ocurrió algo"})

            assert load_entries()[0]["type"] == "nota"


class TestConfirmarAgregar:
    def test_responder_si_guarda_bien_tipado(self):
        with archivo_temporal():
            cliente().post(
                "/agregar/confirmar",
                data={
                    "texto_original": "gasto 5000 pan",
                    "texto_corregido": "gasto: 5000 pan",
                    "respuesta": "si",
                },
            )

            entradas = load_entries()
            assert entradas[0]["type"] == "gasto"
            assert entradas[0]["amount"] == 5000

    def test_responder_no_guarda_el_original_como_nota(self):
        with archivo_temporal():
            cliente().post(
                "/agregar/confirmar",
                data={
                    "texto_original": "gasto 5000 pan",
                    "texto_corregido": "gasto: 5000 pan",
                    "respuesta": "no",
                },
            )

            entradas = load_entries()
            assert entradas[0]["type"] == "nota"
            assert entradas[0]["text"] == "gasto 5000 pan"


class TestBorrar:
    def test_la_pagina_de_confirmacion_no_borra_nada(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})
            entry_id = load_entries()[0]["id"]

            respuesta = cliente().get(f"/borrar/{entry_id}")

            assert respuesta.status_code == 200
            assert len(load_entries()) == 1
            assert b"Borrar" in respuesta.data or b"borrar" in respuesta.data

    def test_el_post_borra_de_verdad(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})
            entry_id = load_entries()[0]["id"]

            cliente().post(f"/borrar/{entry_id}")

            assert load_entries() == []

    def test_borrar_un_id_inexistente_no_rompe_nada(self):
        with archivo_temporal():
            respuesta = cliente().post("/borrar/999", follow_redirects=True)

            assert respuesta.status_code == 200


class TestComandosEnElComposer:
    """El composer entiende los mismos comandos que la terminal, no solo
    capturas nuevas (gasto/tarea/idea/nota)."""

    def test_ayuda_no_guarda_nada_y_responde(self):
        with archivo_temporal():
            respuesta = cliente().post("/agregar", data={"texto": "ayuda"})

            assert load_entries() == []
            assert b"Comandos disponibles" in respuesta.data

    def test_ayuda_aparece_colapsada_por_defecto(self):
        # La lista de comandos es larga; se muestra colapsada (sin "open")
        # para no abrirse siempre expandida, a diferencia de respuestas
        # cortas como un balance.
        with archivo_temporal():
            html = (
                cliente().post("/agregar", data={"texto": "ayuda"}).data.decode("utf-8")
            )

            assert '<details class="respuesta" >' in html

    def test_total_gastos(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})

            respuesta = cliente().post("/agregar", data={"texto": "total gastos"})

            assert "$5.000".encode("utf-8") in respuesta.data
            assert len(load_entries()) == 1  # no agregó un segundo registro

    def test_total_ingresos(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "ingreso: 100000 uber"})

            respuesta = cliente().post("/agregar", data={"texto": "total ingresos"})

            assert "$100.000".encode("utf-8") in respuesta.data
            assert len(load_entries()) == 1  # no agregó un segundo registro

    def test_balance_semana(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "ingreso: 100000 uber"})

            respuesta = cliente().post("/agregar", data={"texto": "balance semana"})

            assert b"Balance" in respuesta.data
            assert "$100.000".encode("utf-8") in respuesta.data

    def test_balance_total(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "ingreso: 100000 uber"})

            respuesta = cliente().post("/agregar", data={"texto": "balance total"})

            assert b"Balance" in respuesta.data
            assert "$100.000".encode("utf-8") in respuesta.data

    def test_balance_dia_aparece_abierto(self):
        with archivo_temporal():
            html = (
                cliente()
                .post("/agregar", data={"texto": "balance dia"})
                .data.decode("utf-8")
            )

            assert '<details class="respuesta" open>' in html

    def test_balance_dia(self):
        with archivo_temporal():
            respuesta = cliente().post("/agregar", data={"texto": "balance dia"})

            assert b"Balance" in respuesta.data

    def test_backup_crea_copia(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})

            respuesta = cliente().post("/agregar", data={"texto": "backup"})

            assert b"Copia de seguridad guardada" in respuesta.data

    def test_crear_recordatorio_y_listarlo(self):
        with archivo_temporal():
            cliente().post(
                "/agregar",
                data={"texto": "recordatorio: 19/10 08:00 sacar la basura"},
            )

            respuesta = cliente().post(
                "/agregar", data={"texto": "listar recordatorios"}
            )

            assert b"sacar la basura" in respuesta.data
            assert load_entries()[0]["type"] == "recordatorio"
            # Creado desde la web, sin chat_id: no hay a quien avisarle.
            assert "chat_id" not in load_entries()[0]

    def test_crear_balance_diario_y_listarlo(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "balance diario: 23:00"})

            respuesta = cliente().post("/agregar", data={"texto": "listar"})

            assert b"23:00" in respuesta.data
            assert load_entries()[0]["type"] == "balance_diario"
            # Creado desde la web, sin chat_id: no hay a quien avisarle.
            assert "chat_id" not in load_entries()[0]

    def test_balance_diario_mensaje_flash_sin_guion_bajo(self):
        # "balance_diario" es el nombre interno del tipo; el mensaje de
        # confirmación no debe mostrarlo tal cual, con el "_" de más.
        with archivo_temporal():
            respuesta = cliente().post(
                "/agregar",
                data={"texto": "balance diario: 23:00"},
                follow_redirects=True,
            )

            assert b"Guardado como balance diario." in respuesta.data
            assert b"balance_diario." not in respuesta.data

    def test_listar_tareas(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "tarea: comprar arroz"})

            respuesta = cliente().post("/agregar", data={"texto": "listar tareas"})

            assert b"comprar arroz" in respuesta.data

    def test_listar_tarea_en_singular(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "tarea: comprar arroz"})

            respuesta = cliente().post("/agregar", data={"texto": "listar tarea"})

            assert b"comprar arroz" in respuesta.data

    def test_hecha_por_id_desde_el_composer(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "tarea: comprar arroz"})
            entry_id = load_entries()[0]["id"]

            respuesta = cliente().post("/agregar", data={"texto": f"hecha {entry_id}"})

            assert load_entries()[0]["done"] is True
            assert b"Marqu" in respuesta.data

    def test_borrar_por_id_desde_el_composer_manda_a_confirmar(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})
            entry_id = load_entries()[0]["id"]

            respuesta = cliente().post("/agregar", data={"texto": f"borrar {entry_id}"})

            assert respuesta.status_code == 302
            assert f"/borrar/{entry_id}" in respuesta.headers["Location"]
            assert len(load_entries()) == 1  # todavía no se borró


class TestHecha:
    def test_marca_una_tarea_como_hecha(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "tarea: comprar arroz"})
            entry_id = load_entries()[0]["id"]

            cliente().post(f"/tareas/{entry_id}/hecha")

            assert load_entries()[0]["done"] is True

    def test_marcar_un_gasto_como_hecha_no_lo_modifica(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})
            entry_id = load_entries()[0]["id"]

            respuesta = cliente().post(
                f"/tareas/{entry_id}/hecha", follow_redirects=True
            )

            assert "done" not in load_entries()[0]
            assert b"no es una tarea" in respuesta.data


class TestCambiarCategoria:
    def test_cambia_la_categoria_de_un_gasto(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 nafta #auto"})
            entry_id = load_entries()[0]["id"]

            respuesta = cliente().post(
                f"/categoria/{entry_id}",
                data={"categoria_nueva": "transporte"},
                follow_redirects=True,
            )

            assert load_entries()[0]["categoria"] == "transporte"
            assert "Categoría actualizada".encode("utf-8") in respuesta.data

    def test_elige_una_categoria_existente_del_select(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 nafta #auto"})
            cliente().post("/agregar", data={"texto": "gasto: 2000 pan #comida"})
            entry_id = load_entries()[0]["id"]

            cliente().post(
                f"/categoria/{entry_id}", data={"categoria_existente": "comida"}
            )

            assert load_entries()[0]["categoria"] == "comida"

    def test_categoria_nueva_tiene_prioridad_sobre_la_existente(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 nafta #auto"})
            entry_id = load_entries()[0]["id"]

            cliente().post(
                f"/categoria/{entry_id}",
                data={"categoria_existente": "auto", "categoria_nueva": "transporte"},
            )

            assert load_entries()[0]["categoria"] == "transporte"

    def test_categoria_vacia_la_borra(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 nafta #auto"})
            entry_id = load_entries()[0]["id"]

            cliente().post(
                f"/categoria/{entry_id}",
                data={"categoria_existente": "", "categoria_nueva": ""},
            )

            assert "categoria" not in load_entries()[0]

    def test_no_es_gasto_ni_ingreso(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "tarea: comprar arroz"})
            entry_id = load_entries()[0]["id"]

            respuesta = cliente().post(
                f"/categoria/{entry_id}",
                data={"categoria_nueva": "auto"},
                follow_redirects=True,
            )

            assert b"no es un gasto ni un ingreso" in respuesta.data

    def test_id_inexistente(self):
        with archivo_temporal():
            respuesta = cliente().post(
                "/categoria/999",
                data={"categoria_nueva": "auto"},
                follow_redirects=True,
            )

            assert respuesta.status_code == 200


class TestUnirCategorias:
    def test_une_dos_categorias_de_gastos(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 nafta #nafta"})
            cliente().post("/agregar", data={"texto": "gasto: 3000 nafta #auto"})

            respuesta = cliente().post(
                "/categorias/unir",
                data={"tipo": "gasto", "desde": "nafta", "hacia": "auto"},
                follow_redirects=True,
            )

            entradas = load_entries()
            assert entradas[0]["categoria"] == "auto"
            assert entradas[1]["categoria"] == "auto"
            assert "Unidas".encode("utf-8") in respuesta.data

    def test_tipo_invalido_no_rompe(self):
        with archivo_temporal():
            respuesta = cliente().post(
                "/categorias/unir",
                data={"tipo": "tarea", "desde": "a", "hacia": "b"},
                follow_redirects=True,
            )

            assert respuesta.status_code == 200

    def test_la_pagina_principal_muestra_el_control_de_unir(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 nafta #auto"})
            cliente().post("/agregar", data={"texto": "gasto: 2000 pan #comida"})

            html = cliente().get("/").data.decode("utf-8")

            assert "Unir categorías" in html

    def test_sin_dos_categorias_no_muestra_el_control(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 nafta #auto"})

            html = cliente().get("/").data.decode("utf-8")

            assert "Unir categorías" not in html


class TestTortaYDetalleDeCategoria:
    def test_la_pagina_principal_dibuja_una_torta(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 3000 nafta #auto"})
            cliente().post("/agregar", data={"texto": "gasto: 1000 pan #comida"})

            html = cliente().get("/").data.decode("utf-8")

            # auto (azul, 75%) y comida (naranja, 25%) en una sola torta
            assert (
                "conic-gradient(#2a78d6 0.00% 75.00%, #eb6834 75.00% 100.00%)" in html
            )

    def test_la_torta_suma_cien_aunque_los_porcentajes_redondeen_mal(self):
        from atlas.web import _gradiente_torta

        items = [
            {"total": 1, "color": "#a"},
            {"total": 1, "color": "#b"},
            {"total": 1, "color": "#c"},
        ]

        assert _gradiente_torta(items).endswith("100.00%)")

    def test_cada_categoria_de_la_leyenda_es_un_link_a_su_detalle(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 2000 pan"})

            html = cliente().get("/?periodo=mes").data.decode("utf-8")

            assert "/categorias/ver?tipo=gasto&amp;nombre=Sin+categor" in html
            assert "periodo=mes" in html

    def test_el_detalle_muestra_solo_los_de_esa_categoria_con_su_total(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 3000 nafta #auto"})
            cliente().post("/agregar", data={"texto": "gasto: 1500 peaje #auto"})
            cliente().post("/agregar", data={"texto": "gasto: 1000 pan #comida"})

            html = (
                cliente()
                .get(
                    "/categorias/ver", query_string={"tipo": "gasto", "nombre": "auto"}
                )
                .data.decode("utf-8")
            )

            assert "$4.500" in html
            assert "2 registro(s)" in html
            assert "peaje" in html
            assert "$1.000" not in html  # el pan es de "comida", no de "auto"

    def test_el_detalle_de_sin_categoria_permite_reasignar_y_vuelve_ahi(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 1000 pan #comida"})
            cliente().post("/agregar", data={"texto": "gasto: 2000 empanadas"})
            entry_id = load_entries()[1]["id"]

            html = (
                cliente()
                .get(
                    "/categorias/ver",
                    query_string={"tipo": "gasto", "nombre": "Sin categoría"},
                )
                .data.decode("utf-8")
            )
            assert "empanadas" in html
            assert 'value="comida"' in html

            respuesta = cliente().post(
                f"/categoria/{entry_id}",
                data={
                    "categoria_existente": "comida",
                    "volver_tipo": "gasto",
                    "volver_nombre": "Sin categoría",
                    "volver_periodo": "",
                },
            )

            assert load_entries()[1]["categoria"] == "comida"
            assert "/categorias/ver" in respuesta.headers["Location"]

            despues = cliente().get(respuesta.headers["Location"]).data.decode("utf-8")
            assert "No queda nada sin categoría" in despues

    def test_reasignar_desde_la_principal_sigue_volviendo_a_la_principal(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 2000 pan"})
            entry_id = load_entries()[0]["id"]

            respuesta = cliente().post(
                f"/categoria/{entry_id}", data={"categoria_nueva": "comida"}
            )

            # Vuelve a la principal, a la pestaña Gastos (Sprint 23).
            assert respuesta.headers["Location"].endswith("/?tab=gasto#registros")

    def test_volver_tipo_invalido_no_redirige_a_cualquier_lado(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 2000 pan"})
            entry_id = load_entries()[0]["id"]

            respuesta = cliente().post(
                f"/categoria/{entry_id}",
                data={"categoria_nueva": "comida", "volver_tipo": "https://malo.com"},
            )

            assert "malo.com" not in respuesta.headers["Location"]
            assert respuesta.headers["Location"].endswith("/?tab=gasto#registros")

    def test_el_detalle_de_ingresos_funciona_igual(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "ingreso: 50000 uber"})

            html = (
                cliente()
                .get(
                    "/categorias/ver",
                    query_string={"tipo": "ingreso", "nombre": "Sin categoría"},
                )
                .data.decode("utf-8")
            )

            assert "Ingresos" in html
            assert "uber" in html
            assert "$50.000" in html

    def test_el_detalle_de_otras_junta_las_categorias_chicas(self):
        with archivo_temporal():
            for indice in range(9):
                cliente().post(
                    "/agregar",
                    data={"texto": f"gasto: {(indice + 1) * 1000} algo #cat{indice}"},
                )

            html = (
                cliente()
                .get(
                    "/categorias/ver", query_string={"tipo": "gasto", "nombre": "Otras"}
                )
                .data.decode("utf-8")
            )

            # cat0 ($1.000) es la más chica: es la única que cae en "Otras"
            assert "1 registro(s)" in html
            assert "cat0" in html

    def test_el_detalle_respeta_el_periodo(self):
        with archivo_temporal() as ruta:
            ruta.write_text(
                '{"id": 1, "created_at": "2020-01-01T10:00:00", "type": "gasto", '
                '"amount": 9000, "description": "viejo", "text": "gasto: 9000 viejo"}\n',
                encoding="utf-8",
            )
            cliente().post("/agregar", data={"texto": "gasto: 2000 nuevo"})

            html = (
                cliente()
                .get(
                    "/categorias/ver",
                    query_string={
                        "tipo": "gasto",
                        "nombre": "Sin categoría",
                        "periodo": "mes",
                    },
                )
                .data.decode("utf-8")
            )

            assert "nuevo" in html
            assert "viejo" not in html

    def test_cambiar_categoria_esta_escondido_y_no_se_aplica_con_un_toque(self):
        # Uso real: un toque en un chip movía el registro en el acto y
        # terminaron 8 registros en categorías equivocadas sin querer.
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 1000 pan #comida"})
            cliente().post("/agregar", data={"texto": "gasto: 2000 empanadas"})

            html = (
                cliente()
                .get(
                    "/categorias/ver",
                    query_string={"tipo": "gasto", "nombre": "Sin categoría"},
                )
                .data.decode("utf-8")
            )

            assert "<summary>Cambiar categoría</summary>" in html
            assert (
                'name="categoria_existente" value=' not in html
            )  # sin botones directos
            assert "Guardar" in html

    def test_tipo_invalido_vuelve_a_la_principal(self):
        with archivo_temporal():
            respuesta = cliente().get(
                "/categorias/ver", query_string={"tipo": "tarea", "nombre": "x"}
            )

            assert respuesta.status_code == 302


class TestArranque:
    def test_el_servidor_no_arranca_en_modo_debug(self):
        # debug=True abre una consola que ejecuta código en esta computadora;
        # con host="0.0.0.0" quedaría al alcance de toda la red.
        from unittest.mock import patch

        from atlas import web

        with patch.object(web.app, "run") as correr, patch.object(
            web, "_lan_ip", return_value=None
        ):
            web.main()

        assert correr.call_args.kwargs["debug"] is False


class TestMontoSinPrefijo:
    def test_palabra_conocida_se_guarda_como_gasto_sin_escribir_gasto(self):
        with archivo_temporal():
            save_entry("gasto", "gasto: 7000 comida")

            cliente().post("/agregar", data={"texto": "comida 5000"})

            ultimo = load_entries()[-1]
            assert ultimo["type"] == "gasto"
            assert ultimo["amount"] == 5000


class TestPagos:
    """Pagos del mes: bloque dentro de Finanzas (antes, página /pagos)."""

    def test_sin_compromisos_invita_a_cargarlos(self):
        with archivo_temporal():
            html = cliente().get("/").data.decode("utf-8")

            assert 'id="pagos"' in html
            assert "Cargá tus gastos fijos" in html

    def test_la_direccion_vieja_lleva_al_bloque(self):
        with archivo_temporal():
            respuesta = cliente().get("/pagos")

            assert respuesta.status_code == 302
            assert respuesta.headers["Location"].endswith("/#pagos")

    def test_categoria_sugiere_las_existentes(self):
        """Para que el pago de una deuda de alquiler caiga en "alquiler"
        y no en una categoría nueva que parte la torta en dos."""
        with archivo_temporal():
            save_entry("gasto", "gasto: 500000 #alquiler")

            html = cliente().get("/").data.decode("utf-8")

            assert 'list="categorias-gasto"' in html
            assert '<option value="alquiler">' in html.split('id="categorias-gasto"')[1]

    def test_las_tortas_van_antes_que_los_pagos(self):
        with archivo_temporal():
            html = cliente().get("/").data.decode("utf-8")

            assert html.index('<div class="tortas">') < html.index('id="pagos"') < html.index('id="registros"')

    def test_notas_no_muestra_los_pagos(self):
        with archivo_temporal():
            html = cliente().get("/notas").data.decode("utf-8")

            assert 'id="pagos"' not in html

    def test_agregar_fijo_y_ver_lo_que_falta_pagar(self):
        with archivo_temporal():
            c = cliente()
            respuesta = c.post(
                "/pagos/nuevo",
                data={"tipo": "fijo", "descripcion": "alquiler", "monto": "250000", "dia": "10"},
            )
            assert respuesta.headers["Location"].endswith("/#pagos")

            html = c.get("/").data.decode("utf-8")

            assert "alquiler" in html
            assert "Falta pagar <strong" in html and "$250.000" in html
            assert "Agregado: alquiler." in html

    def test_datos_invalidos_muestran_el_error(self):
        with archivo_temporal():
            c = cliente()
            c.post("/pagos/nuevo", data={"tipo": "fijo", "descripcion": "x", "monto": "nada"})

            html = c.get("/").data.decode("utf-8")

            assert "El monto tiene que ser un número" in html
            assert load_entries() == []

    def test_pagar_registra_un_gasto_y_lo_pasa_a_ya_pagados(self):
        with archivo_temporal():
            c = cliente()
            c.post("/pagos/nuevo", data={"tipo": "fijo", "descripcion": "alquiler", "monto": "250000"})
            fijo_id = load_entries()[0]["id"]

            c.post(f"/pagos/{fijo_id}/pagar", data={"monto": "250000"})

            gastos = [e for e in load_entries() if e["type"] == "gasto"]
            assert len(gastos) == 1 and gastos[0]["pago_de"] == fijo_id

            html = c.get("/").data.decode("utf-8")
            assert "Todo pagado este mes ✓" in html
            assert "Ya pagados este mes (1)" in html
            assert f'action="/pagos/{fijo_id}/pagar"' not in html

    def test_deuda_muestra_el_saldo_despues_de_un_pago_parcial(self):
        with archivo_temporal():
            c = cliente()
            c.post("/pagos/nuevo", data={"tipo": "deuda", "descripcion": "devolver a ana", "monto": "50000"})
            deuda_id = load_entries()[0]["id"]

            c.post(f"/pagos/{deuda_id}/pagar", data={"monto": "20000"})

            html = c.get("/").data.decode("utf-8")
            assert "ya pagaste $20.000" in html
            assert 'value="30000"' in html
            assert "Deudas <strong" in html and "$30.000" in html

    def test_borrar_un_compromiso_vuelve_al_bloque_de_pagos(self):
        with archivo_temporal():
            c = cliente()
            c.post("/pagos/nuevo", data={"tipo": "fijo", "descripcion": "gimnasio", "monto": "20000"})
            fijo_id = load_entries()[0]["id"]

            respuesta = c.post(f"/borrar/{fijo_id}")

            assert respuesta.headers["Location"].endswith("/#pagos")
            assert load_entries() == []


    def test_fijo_en_dos_pagos_muestra_el_avance_y_la_mitad(self):
        with archivo_temporal():
            c = cliente()
            c.post("/pagos/nuevo", data={"tipo": "fijo", "descripcion": "auto", "monto": "180000", "pagos_por_mes": "2"})
            auto_id = load_entries()[0]["id"]

            html = c.get("/").data.decode("utf-8")
            assert "pago 1 de 2 este mes" in html
            assert 'value="90000"' in html

            c.post(f"/pagos/{auto_id}/pagar", data={"monto": "90000"})
            html = c.get("/").data.decode("utf-8")
            assert "pago 2 de 2 este mes" in html
            assert "Falta pagar <strong" in html and "$90.000" in html


class TestPaginaNotas:
    """Sprint 22: notas, ideas y tareas en su propia página, separadas de
    la plata (pedido de uso real)."""

    def test_la_principal_no_muestra_notas_ni_ideas(self):
        with archivo_temporal():
            save_entry("idea", "idea: modulo de estudio")
            save_entry("gasto", "gasto: 5000 pan")

            html = cliente().get("/").data.decode("utf-8")

            assert "modulo de estudio" not in html
            assert 'class="tab-panel panel-idea"' not in html
            assert '<div class="mov gasto">' in html

    def test_notas_no_muestra_balances_ni_tortas(self):
        with archivo_temporal():
            save_entry("idea", "idea: modulo de estudio")
            save_entry("gasto", "gasto: 5000 pan")

            html = cliente().get("/notas").data.decode("utf-8")

            assert "modulo de estudio" in html
            assert "Gastos por categoría" not in html
            assert 'class="tab-panel panel-gasto"' not in html
            assert '<div class="resumen">' not in html

    def test_menu_finanzas_y_notas_en_las_dos_paginas(self):
        with archivo_temporal():
            for ruta in ("/", "/notas"):
                html = cliente().get(ruta).data.decode("utf-8")

                assert '<nav class="menu">' in html
                assert ">Finanzas</a>" in html and ">Notas</a>" in html
                assert "Plata" not in html

    def test_guardar_desde_notas_vuelve_a_notas(self):
        with archivo_temporal():
            respuesta = cliente().post("/agregar", data={"texto": "idea: algo", "pagina": "notas"})

            assert respuesta.headers["Location"].endswith("/notas")

    def test_guardar_desde_la_principal_vuelve_a_la_principal(self):
        with archivo_temporal():
            respuesta = cliente().post("/agregar", data={"texto": "gasto: 100 pan"})

            assert respuesta.headers["Location"].endswith("/")

    def test_una_pagina_inventada_vuelve_a_la_principal(self):
        with archivo_temporal():
            respuesta = cliente().post("/agregar", data={"texto": "idea: x", "pagina": "http://otro.sitio"})

            assert respuesta.headers["Location"].endswith("/")

    def test_marcar_tarea_hecha_vuelve_a_notas(self):
        with archivo_temporal():
            tarea = save_entry("tarea", "tarea: comprar arroz")

            respuesta = cliente().post(f"/tareas/{tarea['id']}/hecha")

            assert respuesta.headers["Location"].endswith("/notas?tab=tarea#registros")

    def test_borrar_una_nota_vuelve_a_notas_y_un_gasto_a_la_principal(self):
        with archivo_temporal():
            nota = save_entry("nota", "llamar al banco")
            gasto = save_entry("gasto", "gasto: 100 pan")

            assert cliente().post(f"/borrar/{nota['id']}").headers["Location"].endswith("/notas?tab=nota#registros")
            assert cliente().post(f"/borrar/{gasto['id']}").headers["Location"].endswith("/?tab=gasto#registros")

    def test_comando_desde_notas_responde_en_notas(self):
        with archivo_temporal():
            html = cliente().post("/agregar", data={"texto": "ayuda", "pagina": "notas"}).data.decode("utf-8")

            assert "Ver comandos disponibles" in html
            assert '<input type="hidden" name="pagina" value="notas">' in html


class TestVariosALaVez:
    """Sprint 23: marcar varios registros y actuar sobre todos, y volver
    a la misma pestaña en vez de arriba de todo."""

    def test_cada_tarjeta_tiene_casilla_unida_al_formulario_de_su_pestana(self):
        with archivo_temporal():
            gasto = save_entry("gasto", "gasto: 100 pan")

            html = cliente().get("/").data.decode("utf-8")

            assert f'name="ids" value="{gasto["id"]}" form="lote-movimientos"' in html
            assert 'id="lote-movimientos"' in html

    def test_borrar_varios_pasa_por_la_confirmacion_y_no_borra_directo(self):
        with archivo_temporal():
            a = save_entry("gasto", "gasto: 100 pan")
            b = save_entry("gasto", "gasto: 200 leche")

            respuesta = cliente().post(
                "/lote", data={"accion": "borrar", "ids": [a["id"], b["id"]], "pagina": "finanzas", "tab": "gasto"}
            )
            html = respuesta.data.decode("utf-8")

            assert respuesta.status_code == 200
            assert "¿Borrar estos 2 registros?" in html
            assert "pan" in html and "leche" in html
            assert len(load_entries()) == 2

    def test_confirmar_borra_solo_los_marcados_y_vuelve_a_la_pestana(self):
        with archivo_temporal():
            a = save_entry("nota", "uno")
            b = save_entry("nota", "dos")
            c = save_entry("nota", "tres")

            respuesta = cliente().post(
                "/lote/borrar", data={"ids": [a["id"], c["id"]], "pagina": "notas", "tab": "nota"}
            )

            assert [e["id"] for e in load_entries()] == [b["id"]]
            assert respuesta.headers["Location"].endswith("/notas?tab=nota#registros")

    def test_cambiar_categoria_a_varios(self):
        with archivo_temporal():
            a = save_entry("gasto", "gasto: 100 pan")
            b = save_entry("gasto", "gasto: 200 leche")
            otro = save_entry("gasto", "gasto: 300 nafta")

            respuesta = cliente().post(
                "/lote",
                data={"accion": "categoria", "ids": [a["id"], b["id"]], "categoria_nueva": "Comida",
                      "pagina": "finanzas", "tab": "gasto"},
            )

            categorias = {e["id"]: e.get("categoria") for e in load_entries()}
            assert categorias[a["id"]] == categorias[b["id"]] == "comida"
            assert categorias[otro["id"]] != "comida"
            assert respuesta.headers["Location"].endswith("/?tab=gasto#registros")

    def test_marcar_varias_tareas_hechas(self):
        with archivo_temporal():
            a = save_entry("tarea", "tarea: uno")
            b = save_entry("tarea", "tarea: dos")

            cliente().post("/lote", data={"accion": "hecha", "ids": [a["id"], b["id"]], "pagina": "notas", "tab": "tarea"})

            assert all(e.get("done") for e in load_entries())

    def test_sin_marcar_nada_avisa_y_no_hace_nada(self):
        with archivo_temporal():
            save_entry("gasto", "gasto: 100 pan")
            c = cliente()

            respuesta = c.post("/lote", data={"accion": "borrar", "pagina": "finanzas", "tab": "gasto"})
            html = c.get(respuesta.headers["Location"]).data.decode("utf-8")

            assert "No marcaste ningún registro." in html
            assert len(load_entries()) == 1

    def test_al_volver_la_pestana_queda_elegida_y_la_lista_abierta(self):
        with archivo_temporal():
            save_entry("nota", "uno")

            html = cliente().get("/notas?tab=nota").data.decode("utf-8")

            assert 'id="tab-nota"\n      class="tab-radio"\n      checked' in html
            assert '<details class="lista-registros" open>' in html

    def test_una_pestana_inventada_no_rompe(self):
        with archivo_temporal():
            respuesta = cliente().get("/?tab=<b>inyectado</b>")

            assert respuesta.status_code == 200
            assert "<b>inyectado</b>" not in respuesta.data.decode("utf-8")

    def test_borrar_uno_desde_la_tarjeta_vuelve_a_la_misma_pestana(self):
        with archivo_temporal():
            nota = save_entry("nota", "uno")

            html = cliente().get(f"/borrar/{nota['id']}?pagina=notas&tab=nota").data.decode("utf-8")

            assert '<input type="hidden" name="tab" value="nota">' in html
            assert 'href="/notas?tab=nota#registros">Cancelar' in html

    def test_lote_desde_la_pagina_de_categoria_vuelve_a_esa_categoria(self):
        with archivo_temporal():
            a = save_entry("gasto", "gasto: 100 cosa")

            respuesta = cliente().post(
                "/lote",
                data={"accion": "categoria", "ids": [a["id"]], "categoria_nueva": "varios",
                      "volver_tipo": "gasto", "volver_nombre": "Sin categoría"},
            )

            assert "/categorias/ver?tipo=gasto" in respuesta.headers["Location"]

    def test_marcar_todos_arranca_escondido_y_lo_muestra_el_script(self):
        # Sin JavaScript la casilla "Todos" no aparece (no haría nada);
        # el script la muestra. La página funciona igual sin él.
        with archivo_temporal():
            save_entry("nota", "uno")

            html = cliente().get("/notas?tab=nota").data.decode("utf-8")

            assert '<label class="todos" hidden>' in html
            assert '<script src="/static/atlas.js"></script>' in html

            script = cliente().get("/static/atlas.js").data.decode("utf-8")
            assert 'todos.closest("label").hidden = false' in script


class TestBurbujaBorrar:
    """Confirmar un borrado en una burbuja sobre la misma página (con
    JavaScript); sin JavaScript, sigue la página de confirmación."""

    def test_la_burbuja_esta_en_la_pagina_y_manda_a_lote_borrar(self):
        with archivo_temporal():
            html = cliente().get("/").data.decode("utf-8")

            assert '<dialog class="burbuja" id="burbuja-borrar"' in html
            assert 'action="/lote/borrar"' in html

    def test_borrar_de_la_tarjeta_lleva_datos_para_la_burbuja_y_sigue_siendo_un_link(self):
        with archivo_temporal():
            gasto = save_entry("gasto", "gasto: 5000 pan")

            html = cliente().get("/").data.decode("utf-8")

            assert f'data-borrar="{gasto["id"]}" data-resumen="Gasto $5.000 pan"' in html
            assert f'href="/borrar/{gasto["id"]}?pagina=finanzas&amp;tab=todos"' in html

    def test_quitar_un_pago_tambien_usa_la_burbuja(self):
        with archivo_temporal():
            fijo = atlas_main_save_fijo()

            html = cliente().get("/").data.decode("utf-8")

            assert f'href="/borrar/{fijo["id"]}?pagina=pagos" data-borrar="{fijo["id"]}"' in html

    def test_el_script_escribe_los_textos_sin_interpretarlos_como_html(self):
        script = cliente().get("/static/atlas.js").data.decode("utf-8")

        assert "innerHTML" not in script
        assert "textContent" in script


def atlas_main_save_fijo():
    from atlas.main import save_commitment

    return save_commitment("fijo", "alquiler", "250000")


class TestOtraFechaWeb:
    def test_el_selector_esta_y_no_permite_futuro(self):
        with archivo_temporal():
            html = cliente().get("/").data.decode("utf-8")

            assert f'<input type="date" name="fecha" max="{date.today().isoformat()}"' in html
            # El ícono arranca escondido: lo muestra el script.
            assert '<button type="button" class="calendario"' in html and "hidden>📅</button>" in html

    def test_guardar_con_otra_fecha_y_avisarlo(self):
        with archivo_temporal():
            c = cliente()
            ayer = date.today() - timedelta(days=1)

            c.post("/agregar", data={"texto": "gasto: 5000 pan", "fecha": ayer.isoformat()})

            assert load_entries()[0]["created_at"].startswith(ayer.isoformat())
            html = c.get("/").data.decode("utf-8")
            assert f"(con fecha {ayer.strftime('%d/%m/%Y')})" in html

    def test_sin_fecha_se_guarda_hoy(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan", "fecha": ""})

            assert load_entries()[0]["created_at"].startswith(date.today().isoformat())

    def test_fecha_futura_muestra_error_y_no_guarda(self):
        with archivo_temporal():
            c = cliente()
            manana = date.today() + timedelta(days=1)

            c.post("/agregar", data={"texto": "gasto: 5000 pan", "fecha": manana.isoformat()})

            assert load_entries() == []
            assert "La fecha no puede ser futura." in c.get("/").data.decode("utf-8")

    def test_la_pregunta_de_typo_conserva_la_fecha(self):
        with archivo_temporal():
            ayer = (date.today() - timedelta(days=1)).isoformat()
            c = cliente()

            html = c.post("/agregar", data={"texto": "gastos 5000 pan", "fecha": ayer}).data.decode("utf-8")
            assert f'<input type="hidden" name="fecha" value="{ayer}">' in html

            c.post("/agregar/confirmar", data={
                "texto_original": "gastos 5000 pan", "texto_corregido": "gasto: 5000 pan",
                "respuesta": "si", "fecha": ayer,
            })
            assert load_entries()[0]["created_at"].startswith(ayer)


class TestMovimientos:
    """Sprint 26: gastos e ingresos en una sola ventana, con filtro."""

    def test_gastos_e_ingresos_juntos_ordenados_por_fecha(self):
        with archivo_temporal():
            hoy = date.today()
            save_entry("ingreso", "ingreso: 30000 uber", fecha=hoy - timedelta(days=2))
            save_entry("gasto", "gasto: 5000 pan")
            save_entry("gasto", "gasto: 800 cafe", fecha=hoy - timedelta(days=5))

            html = cliente().get("/").data.decode("utf-8").split('id="registros"')[1]

            assert html.index("pan") < html.index("uber") < html.index("cafe")
            assert '<div class="mov-monto">+$30.000</div>' in html

    def test_filtro_solo_gastos(self):
        with archivo_temporal():
            save_entry("ingreso", "ingreso: 30000 uber")
            save_entry("gasto", "gasto: 5000 pan")

            html = cliente().get("/?tab=gasto").data.decode("utf-8").split('id="registros"')[1]

            assert "pan" in html and "uber" not in html
            assert 'class="activo gasto" aria-current="page">Gastos <span class="cuenta">1</span>' in html

    def test_cuentas_del_filtro(self):
        with archivo_temporal():
            save_entry("ingreso", "ingreso: 30000 uber")
            save_entry("gasto", "gasto: 5000 pan")
            save_entry("gasto", "gasto: 100 chicle")

            html = cliente().get("/").data.decode("utf-8")

            assert 'Todos <span class="cuenta">3</span>' in html
            assert 'Gastos <span class="cuenta">2</span>' in html
            assert 'Ingresos <span class="cuenta">1</span>' in html

    def test_despues_de_cambiar_categoria_vuelve_al_mismo_filtro(self):
        with archivo_temporal():
            gasto = save_entry("gasto", "gasto: 5000 pan")

            respuesta = cliente().post(
                f"/categoria/{gasto['id']}",
                data={"categoria_nueva": "comida", "pagina": "finanzas", "tab": "todos"},
            )

            assert respuesta.headers["Location"].endswith("/?tab=todos#registros")

    def test_fecha_legible(self):
        with archivo_temporal():
            save_entry("gasto", "gasto: 5000 pan")
            save_entry("gasto", "gasto: 800 cafe", fecha=date.today() - timedelta(days=1))

            html = cliente().get("/").data.decode("utf-8")

            assert '<div class="mov-meta">Hoy · #' in html
            assert '<div class="mov-meta">Ayer · #' in html

    def test_las_casillas_estan_detras_de_seleccionar(self):
        # Pedido de uso real: las casillas a la vista molestaban. El
        # interruptor tiene que ir antes que la barra y la lista (el CSS
        # usa "~", que solo mira hermanos posteriores).
        with archivo_temporal():
            save_entry("gasto", "gasto: 5000 pan")

            html = cliente().get("/").data.decode("utf-8").split('id="registros"')[1]

            assert '<label class="seleccionar" for="sel-movimientos">' in html
            assert html.index('id="sel-movimientos"') < html.index('id="lote-movimientos"') < html.index('class="mov-lista"')


class TestPestanasDeAbajo:
    """Celular: Inicio · Movimientos · Gráficos · Notas, abajo de todo."""

    def test_por_defecto_inicio(self):
        with archivo_temporal():
            html = cliente().get("/").data.decode("utf-8")

            assert 'class="finanzas vista-inicio"' in html
            assert '<nav class="abajo"' in html

    def test_cada_pestana(self):
        with archivo_temporal():
            for vista in ("movimientos", "graficos"):
                html = cliente().get(f"/?vista={vista}").data.decode("utf-8")
                assert f'class="finanzas vista-{vista}"' in html

            notas = cliente().get("/notas").data.decode("utf-8")
            assert 'class="notas vista-notas"' in notas

    def test_una_vista_inventada_es_inicio(self):
        with archivo_temporal():
            html = cliente().get("/?vista=<script>").data.decode("utf-8")

            assert 'class="finanzas vista-inicio"' in html

    def test_volver_de_una_accion_en_movimientos_queda_en_movimientos(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})

            html = cliente().get("/?tab=gasto").data.decode("utf-8")

            assert 'class="finanzas vista-movimientos"' in html

    def test_en_movimientos_la_lista_esta_abierta(self):
        with archivo_temporal():
            cliente().post("/agregar", data={"texto": "gasto: 5000 pan"})

            html = cliente().get("/?vista=movimientos").data.decode("utf-8")

            assert '<details class="movimientos" id="registros" open>' in html

    def test_anotar_desde_graficos_vuelve_a_graficos(self):
        with archivo_temporal():
            respuesta = cliente().post(
                "/agregar", data={"texto": "gasto: 5000 pan", "vista": "graficos"}
            )

            assert respuesta.headers["Location"].endswith("/?vista=graficos")

    def test_el_periodo_no_saca_de_la_pestana(self):
        with archivo_temporal():
            html = cliente().get("/?vista=graficos").data.decode("utf-8")

            assert 'href="/?periodo=mes&amp;vista=graficos"' in html

    def test_los_colores_estan_en_un_solo_archivo(self):
        with archivo_temporal():
            c = cliente()
            for url in ("/", "/notas"):
                html = c.get(url).data.decode("utf-8")
                assert "tema.css" in html
                assert ":root" not in html

            assert b"--fondo" in c.get("/static/tema.css").data

    def test_el_celular_no_abre_el_teclado_solo(self):
        """Caso real: con autofocus, cada pestaña abría el teclado."""
        with archivo_temporal():
            for url in ("/", "/?vista=movimientos", "/notas"):
                assert "autofocus" not in cliente().get(url).data.decode("utf-8")

