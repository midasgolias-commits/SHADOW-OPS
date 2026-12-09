const port = process.argv[2] || '9275';
const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const t = list.find(x => x.type === 'page');
const ws = new WebSocket(t.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let id = 0; const pend = new Map(); const events = [];
ws.onmessage = e => {
  const m = JSON.parse(e.data);
  if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); }
  else if (m.method) events.push(m);
};
const send = (method, params = {}) => new Promise(res => { const i = ++id; pend.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
await send('Runtime.enable'); await send('Log.enable'); await send('Network.enable'); await send('Page.enable');
await send('Page.reload', { ignoreCache: true });
await new Promise(r => setTimeout(r, 25000));
const state = await send('Runtime.evaluate', {
  expression: `({ ready: document.readyState, game: !!window.__game, menu: document.querySelector('#menu')?.className,
    boot: document.querySelector('.boot-state')?.textContent, pct: document.querySelector('.boot-pct')?.textContent })`,
  returnByValue: true,
});
console.log('STATE ' + JSON.stringify(state.result?.result?.value));
const errs = events.filter(e => e.method === 'Runtime.exceptionThrown').map(e => ({
  method: e.method, text: e.params.exceptionDetails?.exception?.description || e.params.exceptionDetails?.text,
  url: e.params.exceptionDetails?.url, line: e.params.exceptionDetails?.lineNumber }));
const logs = events.filter(e => e.method === 'Log.entryAdded').map(e => ({ level: e.params.entry.level, text: e.params.entry.text, url: e.params.entry.url }));
const bad = events.filter(e => e.method === 'Network.responseReceived' && e.params.response.status >= 400)
  .map(e => e.params.response.status + ' ' + e.params.response.url);
const failed = events.filter(e => e.method === 'Network.loadingFailed').map(e => e.params.errorText + ' ' + e.params.blockedReason);
console.log('EXCEPTIONS ' + JSON.stringify(errs, null, 2));
console.log('LOGS ' + JSON.stringify(logs.slice(-20), null, 2));
console.log('BAD ' + JSON.stringify(bad.slice(-20), null, 2));
console.log('FAILED ' + JSON.stringify(failed.slice(-20), null, 2));
ws.close();
