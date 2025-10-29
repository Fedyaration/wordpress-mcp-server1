# 🚀 Деплой на сервер root@93.189.230.210

## Быстрый старт

### Шаг 1: Подключитесь к серверу

На вашем Mac откройте Terminal:

```bash
ssh root@93.189.230.210
```

Введите пароль root.

---

### Шаг 2: Установите на сервере

После подключения выполните эти команды **НА СЕРВЕРЕ**:

```bash
# Обновить систему
apt update && apt upgrade -y

# Установить зависимости
apt install -y python3 python3-pip python3-venv curl wget ufw

# Создать директорию
mkdir -p /opt/wordpress-mcp-server
cd /opt/wordpress-mcp-server

# Создать Python файл
cat > mcp_sse_server.py << 'EOFPYTHON'
#!/usr/bin/env python3
import asyncio, json, logging, os
from contextlib import asynccontextmanager
from typing import Any, Dict, Optional
import httpx, uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sse_starlette.sse import EventSourceResponse

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

WORDPRESS_URL = os.getenv("WORDPRESS_URL", "https://your-wordpress-site.com/")
WORDPRESS_USERNAME = os.getenv("WORDPRESS_USERNAME", "your-username")
WORDPRESS_PASSWORD = os.getenv("WORDPRESS_PASSWORD", "your-password")
if not WORDPRESS_URL.endswith('/'): WORDPRESS_URL += '/'

class WordPressMCP:
    def __init__(self):
        self.base_url = WORDPRESS_URL
        self.auth = (WORDPRESS_USERNAME, WORDPRESS_PASSWORD)
        self.client = httpx.AsyncClient(timeout=30.0, auth=self.auth, headers={"Content-Type": "application/json"})
        logger.info(f"WordPress client for {self.base_url}")
    async def create_post(self, title: str, content: str, excerpt: str = "", status: str = "publish") -> Dict[str, Any]:
        try:
            response = await self.client.post(f"{self.base_url}wp-json/wp/v2/posts", json={"title": title, "content": content, "excerpt": excerpt, "status": status})
            response.raise_for_status()
            data = response.json()
            return {"success": True, "post_id": data.get("id"), "url": data.get("link", ""), "message": f"Post '{title}' created"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    async def update_post(self, post_id: int, title: Optional[str] = None, content: Optional[str] = None, excerpt: Optional[str] = None) -> Dict[str, Any]:
        try:
            data = {k: v for k, v in {"title": title, "content": content, "excerpt": excerpt}.items() if v is not None}
            response = await self.client.post(f"{self.base_url}wp-json/wp/v2/posts/{post_id}", json=data)
            response.raise_for_status()
            return {"success": True, "post_id": post_id, "url": response.json().get("link", ""), "message": f"Post {post_id} updated"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    async def get_posts(self, per_page: int = 10, page: int = 1) -> Dict[str, Any]:
        try:
            per_page = max(1, min(100, per_page))
            response = await self.client.get(f"{self.base_url}wp-json/wp/v2/posts", params={"per_page": per_page, "page": page})
            response.raise_for_status()
            posts = [{"id": p.get("id"), "title": p.get("title", {}).get("rendered", ""), "url": p.get("link", "")} for p in response.json()]
            return {"success": True, "posts": posts, "count": len(posts)}
        except Exception as e:
            return {"success": False, "message": str(e)}
    async def delete_post(self, post_id: int) -> Dict[str, Any]:
        try:
            await self.client.delete(f"{self.base_url}wp-json/wp/v2/posts/{post_id}")
            return {"success": True, "post_id": post_id, "message": f"Post {post_id} deleted"}
        except Exception as e:
            return {"success": False, "message": str(e)}
    async def close(self):
        await self.client.aclose()

wp_client: Optional[WordPressMCP] = None
MCP_TOOLS = [
    {"name": "create_post", "description": "Create a new WordPress post", "inputSchema": {"type": "object", "properties": {"title": {"type": "string"}, "content": {"type": "string"}, "excerpt": {"type": "string", "default": ""}, "status": {"type": "string", "enum": ["publish", "draft", "private"], "default": "publish"}}, "required": ["title", "content"]}},
    {"name": "update_post", "description": "Update WordPress post", "inputSchema": {"type": "object", "properties": {"post_id": {"type": "integer"}, "title": {"type": "string"}, "content": {"type": "string"}, "excerpt": {"type": "string"}}, "required": ["post_id"]}},
    {"name": "get_posts", "description": "Get WordPress posts", "inputSchema": {"type": "object", "properties": {"per_page": {"type": "integer", "default": 10}, "page": {"type": "integer", "default": 1}}}},
    {"name": "delete_post", "description": "Delete WordPress post", "inputSchema": {"type": "object", "properties": {"post_id": {"type": "integer"}}, "required": ["post_id"]}}
]

@asynccontextmanager
async def lifespan(app: FastAPI):
    global wp_client
    wp_client = WordPressMCP()
    yield
    if wp_client: await wp_client.close()

app = FastAPI(lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/")
async def root():
    return {"name": "WordPress MCP SSE Server", "version": "1.0.0", "tools": [t["name"] for t in MCP_TOOLS]}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "wordpress-mcp-sse-server"}

@app.get("/sse")
async def sse_endpoint(request: Request):
    async def event_generator():
        yield {"event": "endpoint", "data": json.dumps({"url": str(request.base_url).rstrip('/') + '/mcp'})}
        try:
            while True:
                await asyncio.sleep(15)
                yield {"event": "heartbeat", "data": json.dumps({"status": "alive"})}
        except asyncio.CancelledError:
            pass
    return EventSourceResponse(event_generator(), headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

@app.post("/mcp")
async def mcp_endpoint(request: Request):
    try:
        body = await request.json()
        method, request_id, params = body.get("method"), body.get("id", 1), body.get("params", {})
        if method == "initialize":
            return JSONResponse({"jsonrpc": "2.0", "id": request_id, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "wordpress-mcp-server", "version": "1.0.0"}}})
        elif method == "tools/list":
            return JSONResponse({"jsonrpc": "2.0", "id": request_id, "result": {"tools": MCP_TOOLS}})
        elif method == "tools/call":
            tool_name, args = params.get("name"), params.get("arguments", {})
            result = None
            if tool_name == "create_post":
                result = await wp_client.create_post(args.get("title"), args.get("content"), args.get("excerpt", ""), args.get("status", "publish"))
            elif tool_name == "update_post":
                result = await wp_client.update_post(args.get("post_id"), args.get("title"), args.get("content"), args.get("excerpt"))
            elif tool_name == "get_posts":
                result = await wp_client.get_posts(args.get("per_page", 10), args.get("page", 1))
            elif tool_name == "delete_post":
                result = await wp_client.delete_post(args.get("post_id"))
            return JSONResponse({"jsonrpc": "2.0", "id": request_id, "result": {"content": [{"type": "text", "text": json.dumps(result)}]}})
    except Exception as e:
        return JSONResponse({"jsonrpc": "2.0", "id": 1, "error": {"code": -32603, "message": str(e)}}, status_code=500)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
EOFPYTHON

# Создать requirements.txt
echo 'mcp>=1.0.0
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
httpx>=0.25.0
pydantic>=2.5.0
python-dotenv>=1.0.0
sse-starlette>=2.0.0' > requirements.txt

# Создать .env
echo 'WORDPRESS_URL=https://your-wordpress-site.com/
WORDPRESS_USERNAME=admin
WORDPRESS_PASSWORD=your-app-password' > .env

# Virtual environment
python3 -m venv venv
./venv/bin/pip install -q --upgrade pip
./venv/bin/pip install -r requirements.txt

# Systemd service
cat > /etc/systemd/system/wordpress-mcp-server.service << 'EOF'
[Unit]
Description=WordPress MCP Server
After=network.target
[Service]
Type=simple
User=root
WorkingDirectory=/opt/wordpress-mcp-server
Environment=PATH=/opt/wordpress-mcp-server/venv/bin
EnvironmentFile=/opt/wordpress-mcp-server/.env
ExecStart=/opt/wordpress-mcp-server/venv/bin/python mcp_sse_server.py
Restart=always
[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable wordpress-mcp-server
ufw allow 8000/tcp
ufw --force enable

# Cloudflare
wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -O /usr/local/bin/cloudflared
chmod +x /usr/local/bin/cloudflared

echo "✅ Установка завершена!"
```

---

### Шаг 3: Настройте WordPress

```bash
nano /opt/wordpress-mcp-server/.env
```

Измените:
- `WORDPRESS_URL` - ваш WordPress URL
- `WORDPRESS_USERNAME` - username
- `WORDPRESS_PASSWORD` - Application Password

Сохраните: `Ctrl+O`, Enter, `Ctrl+X`

---

### Шаг 4: Запустите сервер

```bash
systemctl start wordpress-mcp-server
systemctl status wordpress-mcp-server
```

---

### Шаг 5: Получите HTTPS URL

```bash
cloudflared tunnel --url http://localhost:8000
```

**Скопируйте URL** который появится!

---

## ✅ Готово!

Используйте URL в ChatGPT:
```
Settings → Connectors → New Connector
URL: https://your-url.trycloudflare.com/sse
```

---

## 📊 Полезные команды

```bash
# Статус
systemctl status wordpress-mcp-server

# Логи
journalctl -u wordpress-mcp-server -f

# Рестарт
systemctl restart wordpress-mcp-server

# Health check
curl http://localhost:8000/health
```

