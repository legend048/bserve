async function loadInfo() {
  const el = document.getElementById("status");
  if (!el) return;
  try {
    const res = await fetch("/data.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    el.textContent = `${data.name} v${data.version} — ${data.message}`;
  } catch (err) {
    el.textContent = `Could not load data.json: ${err.message}`;
  }
}

loadInfo();
