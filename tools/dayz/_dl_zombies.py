import json, os, urllib.request, time
src = r"C:\Users\Coutinho\.cache\opencode\browser-exports\6a623e9bbd9db1b6afda16ca0e0d3d4e76bb0bdacdb0404daf122f88987b1a43\f337b79a-ebb7-49a8-9c9c-b63fdb2b6f24\0\zombie_source_urls.json"
data = json.load(open(src, encoding="utf-8"))
os.makedirs(r"assets\zombies\sketchfab", exist_ok=True)
for name, item in data.items():
    out = rf"assets\zombies\sketchfab\{name}_source.zip"
    t0 = time.time()
    req = urllib.request.Request(item["url"], headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r, open(out, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk: break
            f.write(chunk)
    print(name, os.path.getsize(out), "esperado", item["size"], f"{time.time()-t0:.1f}s")
