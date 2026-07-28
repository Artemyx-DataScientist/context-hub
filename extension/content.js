const HUB = "http://127.0.0.1:8787";
const PROJECT = "default";

async function callHub(method, params) {
  const res = await fetch(HUB, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ method, params: { project: PROJECT, ...params } })
  });
  return res.json();
}

function lastMessageText() {
  const nodes = document.querySelectorAll('[data-message-author-role="assistant"], .markdown');
  return nodes.length ? nodes[nodes.length - 1].innerText : "";
}

function makeButton(label, fn) {
  const b = document.createElement("button");
  b.textContent = label;
  b.style.cssText = "position:fixed;z-index:99999;padding:6px 10px;border-radius:6px;background:#111;color:#fff;font-size:12px;cursor:pointer;";
  b.onclick = fn;
  document.body.appendChild(b);
  return b;
}

const save = makeButton("\uD83D\uDCBE В проект", async () => {
  const text = lastMessageText();
  if (!text) return alert("Нет текста для сохранения");
  await callHub("book.add_research", {
    title: document.title,
    body: text,
    author: location.hostname,
    sources: [location.href]
  });
  save.textContent = "\u2705 Сохранено";
  setTimeout(() => (save.textContent = "\uD83D\uDCBE В проект"), 1500);
});
save.style.right = "20px";
save.style.bottom = "20px";

const pack = makeButton("\uD83D\uDCE6 Context Pack", async () => {
  const r = await callHub("book.build_context_pack", {});
  const text = r.result ? r.result.context_pack : JSON.stringify(r);
  await navigator.clipboard.writeText(text);
  pack.textContent = "\u2705 Скопировано";
  setTimeout(() => (pack.textContent = "\uD83D\uDCE6 Context Pack"), 1500);
});
pack.style.right = "20px";
pack.style.bottom = "60px";
