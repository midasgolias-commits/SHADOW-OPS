const port = process.argv[2] || '9275';
const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const t = list.find(x => x.type === 'page');
const ws = new WebSocket(t.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let id = 0; const pend = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } };
const send = (method, params = {}) => new Promise(res => { const i = ++id; pend.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = await send('Runtime.evaluate', {
  expression: `({ ready: document.readyState, menu: document.querySelector('#menu')?.className, fm: !!document.querySelector('#fmPlay'),
    game: !!window.__game, running: window.__game?.running, started: window.__game?.started, booted: window.__game?.booted,
    title: document.title, body: document.body.innerText.slice(0, 200), perf: performance.now().toFixed(0) })`,
  returnByValue: true,
});
console.log(JSON.stringify(ev.result?.result?.value || ev.result, null, 2));
ws.close();
