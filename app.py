from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.parse
from datetime import datetime, timedelta


TASKS = [
    {"id": 1, "title": "Aprender Python", "done": True},
    {"id": 2, "title": "Probar integración Claude-GitHub", "done": False},
    {"id": 3, "title": "Construir algo genial", "done": False},
]

# Simple user database (in production, use proper database and hashed passwords)
USERS = {
    "admin": "password123",
    "usuario": "mi_password"
}

# Simple session storage (in production, use proper session management)
sessions = {}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            body = b"Hola desde demo-claude-github!"
            content_type = "text/plain"
        elif self.path == "/login":
            body = self.get_login_page().encode('utf-8')
            content_type = "text/html; charset=utf-8"
        elif self.path == "/dashboard":
            if self.is_authenticated():
                body = self.get_dashboard_page().encode('utf-8')
                content_type = "text/html; charset=utf-8"
            else:
                self.send_response(302)
                self.send_header("Location", "/login")
                self.end_headers()
                return
        elif self.path == "/tasks":
            body = json.dumps(TASKS, ensure_ascii=False).encode()
            content_type = "application/json"
        elif self.path == "/health":
            body = json.dumps({"status": "ok"}).encode()
            content_type = "application/json"
        else:
            self.send_response(404)
            self.end_headers()
            return

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path == "/login":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            form_data = urllib.parse.parse_qs(post_data)
            
            username = form_data.get('username', [''])[0]
            password = form_data.get('password', [''])[0]
            
            if username in USERS and USERS[username] == password:
                # Create session
                session_id = f"session_{username}_{datetime.now().timestamp()}"
                sessions[session_id] = {
                    'username': username,
                    'expires': datetime.now() + timedelta(hours=1)
                }
                
                # Redirect to dashboard with session cookie
                self.send_response(302)
                self.send_header("Location", "/dashboard")
                self.send_header("Set-Cookie", f"session_id={session_id}; Path=/")
                self.end_headers()
            else:
                # Login failed - show login page with error
                body = self.get_login_page(error="Usuario o contraseña incorrectos").encode('utf-8')
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def get_session_id(self):
        cookie_header = self.headers.get('Cookie')
        if cookie_header:
            for cookie in cookie_header.split(';'):
                if 'session_id=' in cookie:
                    return cookie.split('=')[1].strip()
        return None

    def is_authenticated(self):
        session_id = self.get_session_id()
        if session_id and session_id in sessions:
            session = sessions[session_id]
            if session['expires'] > datetime.now():
                return True
            else:
                # Session expired
                del sessions[session_id]
        return False

    def get_login_page(self, error=""):
        error_html = f'<p style="color: red;">{error}</p>' if error else ''
        return f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Iniciar Sesión</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 400px;
            margin: 100px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .login-form {{
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            text-align: center;
            color: #333;
            margin-bottom: 30px;
        }}
        input[type="text"], input[type="password"] {{
            width: 100%;
            padding: 12px;
            margin: 8px 0;
            border: 1px solid #ddd;
            border-radius: 4px;
            box-sizing: border-box;
        }}
        button {{
            width: 100%;
            padding: 12px;
            background-color: #007bff;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
        }}
        button:hover {{
            background-color: #0056b3;
        }}
        .credentials {{
            margin-top: 20px;
            padding: 15px;
            background-color: #e9ecef;
            border-radius: 4px;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="login-form">
        <h1>Iniciar Sesión</h1>
        {error_html}
        <form method="POST" action="/login">
            <input type="text" name="username" placeholder="Usuario" required>
            <input type="password" name="password" placeholder="Contraseña" required>
            <button type="submit">Ingresar</button>
        </form>
        
        <div class="credentials">
            <strong>Credenciales de prueba:</strong><br>
            Usuario: admin, Contraseña: password123<br>
            Usuario: usuario, Contraseña: mi_password
        </div>
    </div>
</body>
</html>
"""

    def get_dashboard_page(self):
        session_id = self.get_session_id()
        username = sessions[session_id]['username'] if session_id in sessions else 'Usuario'
        
        return f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .dashboard {{
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            margin-bottom: 30px;
        }}
        .welcome {{
            background-color: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
            padding: 15px;
            border-radius: 4px;
            margin-bottom: 30px;
        }}
        .links {{
            margin-top: 20px;
        }}
        .links a {{
            display: inline-block;
            margin: 10px 10px 10px 0;
            padding: 8px 16px;
            background-color: #007bff;
            color: white;
            text-decoration: none;
            border-radius: 4px;
        }}
        .links a:hover {{
            background-color: #0056b3;
        }}
    </style>
</head>
<body>
    <div class="dashboard">
        <h1>Dashboard</h1>
        <div class="welcome">
            ¡Bienvenido, {username}! Has iniciado sesión correctamente.
        </div>
        
        <p>Esta es tu área privada. Aquí puedes acceder a:</p>
        <ul>
            <li>Gestión de tareas</li>
            <li>Configuración de usuario</li>
            <li>Reportes y estadísticas</li>
        </ul>
        
        <div class="links">
            <a href="/tasks">Ver Tareas (JSON)</a>
            <a href="/health">Estado del Sistema</a>
            <a href="/">Página Principal</a>
        </div>
    </div>
</body>
</html>
"""

    def log_message(self, format, *args):
        print(f"[{self.address_string()}] {format % args}")


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8000), Handler)
    print("Servidor corriendo en http://localhost:8000")
    server.serve_forever()
