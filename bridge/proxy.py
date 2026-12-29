import http.server,json,threading,subprocess,time,sys
from recording import collect

def forward(payload):
    start=time.monotonic()
    first=None
    cmd=['curl.exe','-sN','--max-time','210','-w','%{http_code}','--data-binary','@-','http://127.0.0.1:18379/v1/chat/completions']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
        p.stdin.write(payload)
        p.stdin.close()
        parts=[]
        for line in p.stdout:
            parts.append(line)
            if first is None and line.startswith(b'data:'):
                try:
                    fragment=json.loads(line[5:])['choices'][0]['delta'].get('content')
                    if fragment and fragment.strip():first=round((time.monotonic()-start)*1000,3)
                except (ValueError,KeyError,IndexError,TypeError):pass
        raw=b''.join(parts)
        status=int(raw[-3:]) if raw[-3:].isdigit() else 0
        if p.wait() or not status:return 502,b'{"error":{"code":"bridge_transport"}}',first
        return status,raw[:-3],first

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        payload=self.rfile.read(int(self.headers['Content-Length']))
        start=time.monotonic()
        try:status,raw,first=forward(payload)
        except OSError:status,raw,first=502,b'{"error":{"code":"bridge_io"}}',None
        try:collect(payload,raw,status,round((time.monotonic()-start)*1000,3),first)
        except Exception as exc:print('Recording failed:',type(exc).__name__,file=sys.stderr)
        self.send_response(status)
        self.send_header('Content-Type','text/event-stream' if raw.startswith(b'data:') else 'application/json')
        self.end_headers()
        self.wfile.write(raw)
srv=http.server.HTTPServer(('127.0.0.1',0),H)
threading.Thread(target=srv.serve_forever,daemon=True).start()
