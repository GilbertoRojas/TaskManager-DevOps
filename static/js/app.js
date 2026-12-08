// TaskManager: logica del cliente
const api = "/api/tareas";
const formulario = document.getElementById("formulario");
const mensaje = document.getElementById("mensaje");

function mostrarMensaje(texto, tipo) {
  mensaje.textContent = texto;
  mensaje.className = tipo;
}

async function cargarTareas() {
  const respuesta = await fetch(api);
  const tareas = await respuesta.json();
  const lista = document.getElementById("lista");
  lista.innerHTML = "";
  tareas.forEach((t) => {
    const fila = document.createElement("tr");
    fila.innerHTML = `
      <td>${t.id}</td>
      <td>${escapar(t.nombre)}</td>
      <td>${escapar(t.descripcion || "")}</td>
      <td class="prioridad-${t.prioridad}">${t.prioridad}</td>
      <td>${celdaEstado(t)}</td>
      <td><div class="acciones">${botones(t)}</div></td>`;
    lista.appendChild(fila);
  });
}

function escapar(texto) {
  const div = document.createElement("div");
  div.textContent = texto;
  return div.innerHTML;
}

function celdaEstado(t) {
  const estados = ["Pendiente", "En proceso", "Terminada"];
  return `<select onchange="cambiarEstado(${t.id}, this.value)">` +
    estados.map((e) => `<option ${e === t.estado ? "selected" : ""}>${e}</option>`).join("") +
    "</select>";
}

function botones(t) {
  let html = "";
  html += `<button class="secundario" onclick='editar(${JSON.stringify(t)})'>Editar</button>`;
  html += `<button class="peligro" onclick="eliminar(${t.id})">Eliminar</button>`;
  return html;
}

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const id = document.getElementById("tarea-id").value;
  const datos = {
    nombre: document.getElementById("nombre").value,
    descripcion: document.getElementById("descripcion").value,
  };
  datos.prioridad = document.getElementById("prioridad").value;
  const respuesta = await fetch(id ? `${api}/${id}` : api, {
    method: id ? "PUT" : "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(datos),
  });
  const resultado = await respuesta.json();
  if (!respuesta.ok) {
    mostrarMensaje(resultado.error, "error");
    return;
  }
  mostrarMensaje(resultado.mensaje, "ok");
  limpiarFormulario();
  cargarTareas();
});

function limpiarFormulario() {
  formulario.reset();
  document.getElementById("tarea-id").value = "";
  document.getElementById("titulo-formulario").textContent = "Nueva tarea";
  document.getElementById("cancelar").hidden = true;
}

function editar(t) {
  document.getElementById("tarea-id").value = t.id;
  document.getElementById("nombre").value = t.nombre;
  document.getElementById("descripcion").value = t.descripcion || "";
  document.getElementById("prioridad").value = t.prioridad;
  document.getElementById("titulo-formulario").textContent = `Editar tarea #${t.id}`;
  document.getElementById("cancelar").hidden = false;
}
document.getElementById("cancelar").addEventListener("click", limpiarFormulario);

async function eliminar(id) {
  if (!confirm("¿Eliminar esta tarea?")) return;
  const respuesta = await fetch(`${api}/${id}`, { method: "DELETE" });
  const resultado = await respuesta.json();
  mostrarMensaje(resultado.mensaje || resultado.error, respuesta.ok ? "ok" : "error");
  cargarTareas();
}

async function cambiarEstado(id, estado) {
  const respuesta = await fetch(`${api}/${id}/estado`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ estado }),
  });
  const resultado = await respuesta.json();
  mostrarMensaje(resultado.mensaje || resultado.error, respuesta.ok ? "ok" : "error");
  cargarTareas();
}

cargarTareas();
