// Conecta a um Chrome CDP que JÁ está aberto (não lança navegador) e avalia
// uma expressão. Uso:
//   $env:CDP_PORT='9243'; $env:CDP_EXPR='1+1'; node tools/cdp_eval.mjs
const PORT = Number(process.env.CDP_PORT || 9240);
const EXPR = process.env.CDP_EXPR || '1';
const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const tab = list.find(t => t.type === 'page');
if (!tab) { console.error('sem pagina'); process.exit(2); }
const ws = new WebSocket(tab.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let seq = 0; const pending = new Map();
ws.onmessage = ev => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result); } };
const send = (method, params = {}) => new Promise((res, rej) => { const id = ++seq; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
const r = await send('Runtime.evaluate', { expression: EXPR, returnByValue: true, awaitPromise: true, timeout: 120000 });
if (r.exceptionDetails) { console.error('JS ERRO', r.exceptionDetails.text, r.exceptionDetails.exception?.description); process.exit(1); }
console.log(typeof r.result?.value === 'string' ? r.result.value : JSON.stringify(r.result?.value, null, 2));
ws.close();
