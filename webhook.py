#!/usr/bin/env python3
"""webhook - Simple webhook receiver and logger."""
import http.server, json, sys, argparse, time, os

LOG_FILE = None

class WebhookHandler(http.server.BaseHTTPRequestHandler):
    def _handle(self):
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length) if length else b''
        entry = {
            'time': time.strftime('%Y-%m-%dT%H:%M:%S'),
            'method': self.command,
            'path': self.path,
            'headers': dict(self.headers),
            'body_size': len(body),
        }
        ct = self.headers.get('Content-Type', '')
        try:
            if 'json' in ct: entry['json'] = json.loads(body)
            else: entry['body'] = body.decode(errors='replace')[:2000]
        except: entry['body'] = body.decode(errors='replace')[:2000]
        
        print(f"\n{'='*60}")
        print(f"[{entry['time']}] {self.command} {self.path}")
        for k, v in self.headers.items():
            if k.lower() not in ('host','user-agent','content-length','content-type'): continue
            print(f"  {k}: {v}")
        if 'json' in entry:
            print(json.dumps(entry['json'], indent=2)[:500])
        elif entry.get('body'):
            print(entry['body'][:500])
        print(f"{'='*60}")
        
        if LOG_FILE:
            with open(LOG_FILE, 'a') as f: f.write(json.dumps(entry) + '\n')
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({'ok': True, 'received': entry['time']}).encode())
    
    do_POST = do_PUT = do_PATCH = do_DELETE = _handle
    def do_GET(self): self._handle()
    def log_message(self, *a): pass

def main():
    p = argparse.ArgumentParser(description='Webhook receiver')
    p.add_argument('-p', '--port', type=int, default=9000)
    p.add_argument('-b', '--bind', default='0.0.0.0')
    p.add_argument('-l', '--log', help='Log file (JSONL)')
    args = p.parse_args()
    
    global LOG_FILE
    LOG_FILE = args.log
    
    server = http.server.HTTPServer((args.bind, args.port), WebhookHandler)
    print(f"Webhook receiver on http://{args.bind}:{args.port}")
    print(f"Send webhooks to any path. Ctrl+C to stop.")
    if args.log: print(f"Logging to {args.log}")
    try: server.serve_forever()
    except KeyboardInterrupt: print("\nStopped.")

if __name__ == '__main__':
    main()
