"use strict";
const el = id => document.getElementById(id);
let token = "", project, offset = 0, pendingDelete = null, recent = [];
const pageSize = 12;

function node(tag, value) {
  const item = document.createElement(tag);
  item.textContent = value;
  return item;
}

function status(message, error = false) {
  el("status").textContent = message;
  el("status").classList.toggle("error", error);
}

function reset() {
  token = ""; recent = []; pendingDelete = null; offset = 0; project = null;
  for (const id of ["documents", "results", "recent", "excerpt", "project", "detail-title", "detail-meta", "counts"]) el(id).replaceChildren();
  for (const id of ["login", "search", "upload"]) el(id).reset();
  el("history").hidden = el("library").hidden = el("leave").hidden = true;
  el("detail").close(); el("gate").hidden = false; el("token").focus();
}

async function api(path, options = {}) {
  const response = await fetch("/api/v1/" + path, {
    ...options, cache: "no-store", credentials: "omit", redirect: "error",
    headers: {...options.headers, Authorization: "Bearer " + token}
  });
  if (response.status === 401) { reset(); throw new Error("La clave no es válida."); }
  if (!response.ok) {
    const messages = {403:"Se necesita una clave de escritura.", 404:"La referencia ya no está disponible.",
      413:"El archivo supera el límite.", 415:"Formato de envío incorrecto.", 422:"Revisa los datos o el formato del archivo."};
    throw new Error(messages[response.status] || "La operación no pudo completarse.");
  }
  return response.status === 204 ? null : response.json();
}

let busy = false;
function action(fn) {
  return async event => {
    event.preventDefault();
    if (busy) return;
    busy = true;
    document.querySelector("main").setAttribute("aria-busy","true");
    status("");
    try { await fn(); } catch (error) { status(error.message, true); }
    finally { busy = false; document.querySelector("main").removeAttribute("aria-busy"); }
  };
}

function view(docs) {
  el("docs-panel").hidden = !docs; el("search-panel").hidden = docs;
  const active = el(docs ? "tab-docs" : "tab-search");
  el(docs ? "tab-search" : "tab-docs").removeAttribute("aria-current");
  active.setAttribute("aria-current","page");
}

async function refresh() {
  project = await api("project");
  el("counts").textContent = project.documents + " documentos · " + project.chunks + " fragmentos";
  el("project").textContent = project.project;
  el("mode").hidden = project.strategies.length < 2;
  el("upload").hidden = project.access !== "write";
}

function locationLabel(loc) {
  const label = {line:"Línea", page:"Página", paragraph:"Párrafo", row:"Fila"}[loc.unit];
  return [loc.sheet, label + " " + loc.start + (loc.end !== loc.start ? "–" + loc.end : "")].filter(Boolean).join(" · ");
}

function detail(title, meta, text, doc = null) {
  pendingDelete = doc; el("detail-title").textContent = title;
  el("detail-meta").textContent = meta; el("excerpt").textContent = text; el("excerpt").hidden = !text;
  el("remove").hidden = !doc; el("detail").showModal();
}

async function search() {
  const query = el("query").value.trim();
  if (!query) return;
  const strategy = el("strategy").value;
  const hits = await api("search", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({query,strategy})});
  el("results").replaceChildren();
  for (const hit of hits) {
    const ref = hit.reference, doc = ref.document, card = document.createElement("article");
    const cite = node("button","Abrir cita · " + locationLabel(ref.location));
    cite.onclick = action(async () => {
      const current = await api("documents/" + doc.document_id + "/chunks/" + ref.chunk_id);
      detail(current.reference.document.path, locationLabel(current.reference.location) + " · v" + current.reference.document.version, current.text);
    });
    card.append(node("strong",doc.path), node("p",hit.text), cite);
    el("results").append(card);
  }
  recent = [{query,strategy}, ...recent.filter(q => q.query !== query || q.strategy !== strategy)].slice(0,8);
  el("recent").replaceChildren(...recent.map(entry => {
    const button = node("button",entry.strategy === "fts5" ? entry.query : entry.query + " · " + entry.strategy);
    button.onclick = action(async () => { el("query").value = entry.query; el("strategy").value = entry.strategy; await search(); }); return button;
  }));
  el("history").hidden = false; status(hits.length ? hits.length + " fragmentos recuperados." : "Sin resultados.");
}

async function list() {
  const docs = await api("documents?limit=" + pageSize + "&offset=" + offset);
  el("documents").replaceChildren();
  for (const doc of docs) {
    const row = document.createElement("li"), info = document.createElement("div");
    info.append(node("strong",doc.path),node("small","Versión " + doc.version + " · " + doc.kind));
    row.append(info);
    if (project.access === "write") {
      const remove = node("button","Borrar");
      remove.onclick = action(() => detail("Borrar documento", doc.path, "Se retirará del índice del proyecto.", doc));
      row.append(remove);
    }
    el("documents").append(row);
  }
  el("previous").disabled = offset === 0;
  el("next").disabled = offset + pageSize >= project.documents;
  el("page").textContent = docs.length ? (offset+1)+"–"+(offset+docs.length)+" de "+project.documents : "Sin documentos";
}

el("login").onsubmit = action(async () => {
  token = el("token").value; el("token").value = "";
  await refresh(); el("gate").hidden = true; el("library").hidden = el("leave").hidden = false;
  view(false); el("query").focus();
});
el("leave").onclick = action(() => { reset(); status("Sesión cerrada."); });
el("tab-search").onclick = action(() => view(false));
el("tab-docs").onclick = action(async () => { view(true); await refresh(); await list(); });
el("search").onsubmit = action(search);
el("upload").onsubmit = action(async () => {
  const file = el("file").files[0];
  if (!file || file.size > 8388608) throw new Error("Selecciona un archivo de hasta 8 MiB.");
  const indexed = await api("documents?filename="+encodeURIComponent(file.name), {
    method:"POST",headers:{"Content-Type":"application/octet-stream"},body:file
  });
  el("upload").reset(); offset = 0; await refresh(); await list(); status("Indexado · versión " + indexed.version);
});
el("previous").onclick = action(async () => { offset=Math.max(0,offset-pageSize); await list(); });
el("next").onclick = action(async () => { offset+=pageSize; await list(); });
el("close").onclick = () => el("detail").close();
el("remove").onclick = action(async () => {
  const doc = pendingDelete; el("detail").close();
  await api("documents/"+doc.document_id+"?confirm=true",{method:"DELETE"});
  offset=0; await refresh(); await list(); status("Documento eliminado.");
});
