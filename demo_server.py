import json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs
from demo_app import cart_total
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            p=urlsplit(self.path)
            if p.path=='/health': d={'status':'ready'}
            elif p.path=='/cart':
                q=parse_qs(p.query);d={'total':cart_total(float(q['price'][0]),int(q['quantity'][0]))}
            else:d={'app':'GirGit sandbox shopping cart'}
            body=json.dumps(d).encode();self.send_response(200)
        except Exception:
            body=b'{"error":"invalid input"}';self.send_response(400)
        self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body)
ThreadingHTTPServer(('0.0.0.0',8080),Handler).serve_forever()
