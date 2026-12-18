"""Inventory Tracker - small web app with SQLite database.
Run: python3 app.py  then open http://localhost:8000
Built with Python standard library only (http.server + sqlite3).
"""
import sqlite3, json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

DB="inventory.db"
def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY,item TEXT,quantity INTEGER,location TEXT)")
    return c

HTML="""<!doctype html><html><head><title>Inventory Tracker</title></head><body>
<h1>Inventory Tracker</h1><p>Track stock digitally instead of handwritten sheets.</p>
<form method=POST action=/add><input name=item placeholder=Item required>
<input name=quantity type=number placeholder=Quantity required>
<input name=location placeholder=Location><button>Add</button></form>
<ul id=list></ul><script>
fetch('/api/items').then(r=>r.json()).then(d=>{document.getElementById('list').innerHTML=d.map(i=>`<li>${i.item} — ${i.quantity} @ ${i.location}</li>`).join('')});
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/api/items':
            rows=[dict(r) for r in db().execute("SELECT * FROM items")]
            body=json.dumps(rows).encode(); self.send_response(200); self.send_header('Content-Type','application/json')
        else:
            body=HTML.encode(); self.send_response(200); self.send_header('Content-Type','text/html')
        self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        n=int(self.headers.get('Content-Length',0)); data=parse_qs(self.rfile.read(n).decode())
        c=db(); c.execute("INSERT INTO items(item,quantity,location) VALUES(?,?,?)",(data['item'][0],int(data['quantity'][0]),data.get('location',[''])[0])); c.commit()
        self.send_response(303); self.send_header('Location','/'); self.end_headers()
if __name__=='__main__':
    print('http://localhost:8000'); HTTPServer(('localhost',8000),H).serve_forever()
