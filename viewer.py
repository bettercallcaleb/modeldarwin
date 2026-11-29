import argparse,io,json,math,time
from pathlib import Path
from functools import lru_cache
from http.server import HTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
from PIL import Image
from snapshot import Snapshot
HTML='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ModelDarwin | World Explorer</title><style>
*{box-sizing:border-box}body{background:#111820;color:#e9edf1;font:16px system-ui;margin:0}main{max-width:920px;margin:auto;padding:24px}h1{font-size:26px;margin:8px 0}p{color:#b1bdc7;line-height:1.5}.layout{display:grid;grid-template-columns:minmax(0,1fr) 240px;gap:20px}img{width:100%;aspect-ratio:1;image-rendering:pixelated;background:#696969;border:1px solid #45515a}label{display:block;margin:18px 0 4px;color:#d0d9e0}input,select,button{width:100%;accent-color:#b8cde0}select,button{padding:9px;background:#26333d;color:white;border:1px solid #54606c;border-radius:6px}.legend{font-size:13px;color:#b1bdc7;margin-top:12px}.chip{display:inline-block;width:12px;height:12px;margin:0 4px 0 8px}#status{font-size:13px;min-height:24px}@media(max-width:650px){.layout{grid-template-columns:1fr}main{padding:12px}}
</style></head><body><main><small>MODELDARWIN / P57b</small><h1>Persistent World Explorer</h1><p>Explore a reconstructed synthetic world from a saved state. No camera replay, model inference or ground-truth geometry is used when changing the view.</p><div class="layout"><div><img id="view" alt="Reconstructed three-dimensional world"><div class="legend"><i class="chip" style="background:#696969"></i>Unknown <i class="chip" style="background:#464d5a"></i>Road <i class="chip" style="background:#f0eac4"></i>Observed paint <i class="chip" style="background:#378ce1"></i>Vehicle <i class="chip" style="background:#e68c37"></i>Pedestrian</div></div><div><label for="world">Recorded world state</label><select id="world"></select><label for="az">Orbit <span id="av">0°</span></label><input id="az" type="range" min="-180" max="180" value="0"><label for="el">Elevation <span id="ev">35°</span></label><input id="el" type="range" min="5" max="85" value="35"><label for="di">Distance <span id="dv">20</span></label><input id="di" type="range" min="6" max="50" value="20"><p id="status" aria-live="polite">Loading snapshots…</p><button id="reset">Reset camera</button><p class="legend">Frozen snapshots, not a live driving system. Unobserved space remains gray. CPU rendering at 256 × 256.</p></div></div></main><script>
const $=id=>document.getElementById(id);let timer,serial=0;
function update(){const id=++serial;const q=new URLSearchParams({world:$('world').value,az:$('az').value,el:$('el').value,di:$('di').value});$('av').textContent=$('az').value+'°';$('ev').textContent=$('el').value+'°';$('dv').textContent=$('di').value;$('status').textContent='Rendering…';const start=performance.now();fetch('/render?'+q).then(r=>{if(!r.ok)throw Error(r.status);return r.blob()}).then(blob=>{if(id!==serial)return;const old=$('view').src;$('view').src=URL.createObjectURL(blob);if(old.startsWith('blob:'))URL.revokeObjectURL(old);$('status').textContent='Rendered in '+Math.round(performance.now()-start)+' ms'}).catch(()=>{if(id===serial)$('status').textContent='Render unavailable'})}
function queue(){clearTimeout(timer);timer=setTimeout(update,100)}
for(const id of ['world','az','el','di'])$(id).addEventListener('input',queue);
$('reset').onclick=()=>{$('az').value=0;$('el').value=35;$('di').value=20;update()};
fetch('/worlds').then(r=>r.json()).then(items=>{for(const item of items){const o=document.createElement('option');o.value=item.id;o.textContent=item.id+' ('+Math.round(item.bytes/1024)+' KiB)';$('world').append(o)}update()});
</script></body></html>'''
def make_server(folder,port):
    files={f.stem:f for f in sorted(folder.glob('world-*.npz'))}
    assert files
    @lru_cache(maxsize=2)
    def load(name):return Snapshot(files[name])
    class Handler(BaseHTTPRequestHandler):
        def send(self,data,mime,code=200):
            self.send_response(code);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
        def do_GET(self):
            u=urlparse(self.path);q=parse_qs(u.query)
            if u.path=='/':return self.send(HTML.encode(),'text/html; charset=utf-8')
            if u.path=='/worlds':return self.send(json.dumps([dict(id=k,bytes=f.stat().st_size) for k,f in files.items()]).encode(),'application/json')
            if u.path=='/render':
                try:
                    name=q['world'][0];az,el,di=(float(q[k][0]) for k in ['az','el','di'])
                    assert name in files and all(math.isfinite(x) for x in [az,el,di]) and -360<=az<=360 and 5<=el<=85 and 6<=di<=50
                    s=load(name);im=s.render(s.orbit(az,el,di))[2][0]
                    b=io.BytesIO();Image.fromarray(im).save(b,format='PNG');return self.send(b.getvalue(),'image/png')
                except (KeyError,ValueError,AssertionError):return self.send(b'Invalid view','text/plain',400)
            return self.send(b'Not found','text/plain',404)
    return HTTPServer(('127.0.0.1',port),Handler)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--snapshots',type=Path,default=Path('snapshots'));p.add_argument('--port',type=int,default=8765);a=p.parse_args()
    with make_server(a.snapshots,a.port) as s:
        print(f'http://127.0.0.1:{a.port}',flush=True);s.serve_forever()
