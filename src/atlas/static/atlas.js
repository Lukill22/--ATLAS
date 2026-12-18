// Mejoras opcionales de la web de Atlas. Todo funciona igual sin este
// archivo: sin JavaScript, "Todos" no aparece y borrar lleva a la página
// de confirmación en vez de mostrar la burbuja.

// "Todos" y contador de marcados en cada barra de marcados (form.lote).
document.querySelectorAll("form.lote").forEach(function (lote) {
  var casillas = document.querySelectorAll('input[name="ids"][form="' + lote.id + '"]');
  var todos = lote.querySelector(".marcar-todos");
  var contador = lote.querySelector(".contador");

  if (!todos || !casillas.length) return;

  todos.closest("label").hidden = false;

  function actualizar() {
    var marcadas = Array.prototype.filter.call(casillas, function (c) { return c.checked; }).length;
    contador.textContent = marcadas === 0 ? "Marcados:"
      : marcadas === 1 ? "1 marcado" : marcadas + " marcados";
    todos.checked = marcadas === casillas.length;
    todos.indeterminate = marcadas > 0 && marcadas < casillas.length;
  }

  todos.addEventListener("change", function () {
    casillas.forEach(function (c) { c.checked = todos.checked; });
    actualizar();
  });
  casillas.forEach(function (c) { c.addEventListener("change", actualizar); });
  actualizar();
});

// Burbuja para confirmar un borrado sin salir de la página. Arma el mismo
// formulario que la página de confirmación (ids + a dónde volver) y lo
// manda a /lote/borrar. Los textos se ponen con textContent, nunca como
// HTML, así una nota con "<" no puede inyectar nada.
(function () {
  var dialogo = document.getElementById("burbuja-borrar");

  if (!dialogo || typeof dialogo.showModal !== "function") return;

  var formulario = dialogo.querySelector("form");
  var titulo = dialogo.querySelector(".burbuja-titulo");
  var lista = dialogo.querySelector(".burbuja-lista");
  var ocultos = dialogo.querySelector(".burbuja-ocultos");
  var CAMPOS_VOLVER = ["pagina", "tab", "periodo", "volver_tipo", "volver_nombre", "volver_periodo"];

  function oculto(nombre, valor) {
    var input = document.createElement("input");
    input.type = "hidden";
    input.name = nombre;
    input.value = valor;
    ocultos.appendChild(input);
  }

  // registros: [{id, resumen}]; volver: {pagina: ..., tab: ...}
  function abrir(registros, volver) {
    titulo.textContent = registros.length === 1
      ? "¿Borrar este registro?"
      : "¿Borrar estos " + registros.length + " registros?";
    lista.textContent = "";
    ocultos.textContent = "";

    registros.forEach(function (r) {
      var item = document.createElement("li");
      item.textContent = "#" + r.id + " — " + r.resumen;
      lista.appendChild(item);
      oculto("ids", r.id);
    });

    CAMPOS_VOLVER.forEach(function (campo) {
      if (volver[campo]) oculto(campo, volver[campo]);
    });

    dialogo.showModal();
  }

  dialogo.querySelector(".burbuja-cancelar").addEventListener("click", function () {
    dialogo.close();
  });
  // Tocar afuera de la burbuja también cancela.
  dialogo.addEventListener("click", function (evento) {
    if (evento.target === dialogo) dialogo.close();
  });

  // "Borrar" de una tarjeta: un link a la página de confirmación, con los
  // datos de vuelta en la dirección.
  document.querySelectorAll("a[data-borrar]").forEach(function (link) {
    link.addEventListener("click", function (evento) {
      evento.preventDefault();
      var parametros = new URL(link.href).searchParams;
      var volver = {};
      CAMPOS_VOLVER.forEach(function (campo) { volver[campo] = parametros.get(campo); });
      abrir([{ id: link.dataset.borrar, resumen: link.dataset.resumen }], volver);
    });
  });

  // "Borrar" de la barra de marcados.
  document.querySelectorAll("form.lote").forEach(function (lote) {
    lote.addEventListener("submit", function (evento) {
      if (!evento.submitter || evento.submitter.value !== "borrar") return;

      var marcadas = document.querySelectorAll('input[name="ids"][form="' + lote.id + '"]:checked');

      // Sin nada marcado, que lo avise el servidor como siempre.
      if (!marcadas.length) return;

      evento.preventDefault();
      var volver = {};
      CAMPOS_VOLVER.forEach(function (campo) {
        var input = lote.querySelector('input[name="' + campo + '"]');
        volver[campo] = input ? input.value : "";
      });
      abrir(Array.prototype.map.call(marcadas, function (c) {
        return { id: c.value, resumen: c.dataset.resumen };
      }), volver);
    });
  });
})();

// Otra fecha: el ícono 📅 abre el calendario del navegador y, si se
// elige un día, lo muestra ("📅 3/12") para que se vea que no es hoy.
(function () {
  var contenedor = document.querySelector(".fecha-registro");

  if (!contenedor) return;

  var boton = contenedor.querySelector(".calendario");
  var campo = contenedor.querySelector('input[type="date"]');

  if (!boton || !campo || typeof campo.showPicker !== "function") return;

  contenedor.classList.add("con-js");
  boton.hidden = false;

  function mostrar() {
    if (campo.value) {
      var partes = campo.value.split("-");  // AAAA-MM-DD
      boton.textContent = "📅 " + Number(partes[2]) + "/" + Number(partes[1]);
      boton.classList.add("elegida");
      boton.title = "Se va a cargar con esta fecha (tocá para cambiarla)";
    } else {
      boton.textContent = "📅";
      boton.classList.remove("elegida");
      boton.title = "Cargar con otra fecha";
    }
  }

  boton.addEventListener("click", function () {
    try {
      campo.showPicker();
    } catch (error) {
      // Algunos navegadores no dejan abrirlo así: mostrar el campo común.
      contenedor.classList.remove("con-js");
      boton.hidden = true;
      campo.focus();
    }
  });
  campo.addEventListener("change", mostrar);
  mostrar();
})();

// Cursor listo en el cuadro para anotar, pero solo con mouse (la compu).
// Era "autofocus" en el HTML: en el celular abría el teclado cada vez que
// se cambiaba de pestaña.
(function () {
  var cuadro = document.querySelector('#capturar input[name="texto"]');

  if (cuadro && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    cuadro.focus();
  }
})();
