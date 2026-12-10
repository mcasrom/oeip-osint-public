(() => {
  const fmt = (value) => value || "sin fecha";
  const render = (target, rows, kind) => {
    if (!target || !Array.isArray(rows)) return;
    target.replaceChildren();
    rows.slice(0, 10).forEach((row) => {
      const li = document.createElement("li");
      li.className = "recent-item";
      const time = document.createElement("time");
      time.dateTime = row.fecha || "";
      time.textContent = row.fecha || "";
      const box = document.createElement("div");
      const link = document.createElement("a");
      link.href = row.url;
      link.target = "_blank";
      link.rel = "noopener";
      link.textContent = row.titulo || "";
      const meta = document.createElement("span");
      meta.className = "recent-meta";
      meta.textContent = `${row.tema || "Sin clasificar"} · ${kind === "eb" ? (row.institucion || "") : `Estudio ${row.estudio || row.id}`}`;
      box.append(link, meta);
      li.append(time, box);
      target.append(li);
    });
  };
  fetch(`/data/v1/recientes.json?v=${Date.now()}`, { cache: "no-store" })
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
    .then((data) => {
      const updated = document.getElementById("recent-updated");
      if (updated) updated.textContent = fmt(data.updated);
      render(document.getElementById("eb-recent"), data.eurobarometros, "eb");
      render(document.getElementById("cis-recent"), data.cis, "cis");
    })
    .catch(() => {});
})();
