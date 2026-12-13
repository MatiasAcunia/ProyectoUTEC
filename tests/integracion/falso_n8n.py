"""Servidor HTTP local que imita al webhook pero devuelve respuestas que incumplen el contrato."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
        i = body["id"]
        base = {"id": i, "category": "cursos", "status": "resolved", "answer": "Texto", "reason": None, "sources": ["cursos"]}
        casos = {
            "contrato_json": b"esto no es json",
            "contrato_id": dict(base, id="otro_id"),
            "contrato_faltan": {"id": i, "status": "resolved"},
            "contrato_coherencia": dict(base, reason="no deberia tener reason"),
            "contrato_fuente": dict(base, sources=["cursos", "inventada"]),
            "contrato_duplicadas": dict(base, sources=["cursos", "cursos"]),
            "contrato_sinfuente": dict(base, sources=[]),
        }
        r = casos[i]
        data = r if isinstance(r, bytes) else json.dumps(r).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass

HTTPServer(("127.0.0.1", 5699), H).serve_forever()
