const $ = (id) => document.getElementById(id);
let last = null;
const added = new Set();
const removed = new Set();

async function draft(reuse) {
  $("status").textContent = "Working...";
  $("go").disabled = true;
  const body = reuse
    ? { idea: last.idea, labels: last.labels, added: [...added], removed: [...removed] }
    : { idea: $("idea").value };
  try {
    const res = await fetch("/scope", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error);
    last = { idea: body.idea, labels: data.labels };
    show(data);
    $("status").textContent = "";
  } catch (e) {
    $("status").textContent = e.message;
  } finally {
    $("go").disabled = false;
  }
}

function show(data) {
  const box = $("items");
  box.replaceChildren(box.querySelector("legend"));
  const inScope = new Set(data.scope.map((r) => r.id));
  for (const item of data.catalog) {
    const label = document.createElement("label");
    const tick = document.createElement("input");
    tick.type = "checkbox";
    tick.checked = inScope.has(item.id);
    tick.onchange = () => {
      (tick.checked ? added : removed).add(item.id);
      (tick.checked ? removed : added).delete(item.id);
      draft(true);
    };
    label.append(tick, " " + item.name);
    box.append(label);
  }
  box.hidden = false;
  $("sheet").textContent = data.markdown;
}

$("go").onclick = () => {
  added.clear();
  removed.clear();
  draft(false);
};
