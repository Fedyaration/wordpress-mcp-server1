#!/usr/bin/env python3
"""
WordPress MCP SSE Server for OpenAI and ChatGPT
Allows ChatGPT to create, update, get, and delete WordPress posts via MCP protocol
"""

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from typing import Optional, Dict, Any, List

import httpx
import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sse_starlette.sse import EventSourceResponse
from mcp.server import Server
from mcp.types import Tool, TextContent

# ==========================================
# CONFIGURATION
# ==========================================
# ВАЖНО: Измените эти настройки на ваши!
WORDPRESS_URL = "https://your-wordpress-site.com/"
WORDPRESS_USERNAME = "your-username"
WORDPRESS_PASSWORD = "your-password"  # Используйте Application Password!

# Настройки сервера
SERVER_NAME = "WordPress MCP SSE Server"
SERVER_VERSION = "1.0.0"
MCP_PROTOCOL_VERSION = "2024-11-05"

# ==========================================
# LOGGING
# ==========================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==========================================
# WORDPRESS MCP CLIENT
# ==========================================
class WordPressMCP:
    """WordPress REST API клиент для MCP сервера"""
    
    def __init__(self, url: str, username: str, password: str):
        self.base_url = url.rstrip('/')
        self.api_url = f"{self.base_url}/wp-json/wp/v2"
        self.auth = (username, password)
        self.client = httpx.AsyncClient(
            auth=self.auth,
            timeout=30.0,
            headers={'Content-Type': 'application/json'}
        )
        logger.info(f"WordPress MCP client initialized for {self.base_url}")
    
    async def create_post(
        self,
        title: str,
        content: str,
        excerpt: str = "",
        status: str = "publish"
    ) -> Dict[str, Any]:
        """
        Создать новый WordPress пост
        
        Args:
            title: Заголовок поста
            content: Содержимое поста (HTML)
            excerpt: Краткое описание
            status: Статус поста (publish, draft, private)
        
        Returns:
            Dict с результатом операции
        """
        try:
            logger.info(f"Creating WordPress post: {title[:50]}...")
            
            data = {
                "title": title,
                "content": content,
                "excerpt": excerpt,
                "status": status
            }
            
            response = await self.client.post(
                f"{self.api_url}/posts",
                json=data
            )
            response.raise_for_status()
            
            post_data = response.json()
            post_id = post_data.get('id')
            post_url = post_data.get('link')
            
            logger.info(f"✅ Post created successfully: ID {post_id}")
            
            return {
                "success": True,
                "post_id": post_id,
                "url": post_url,
                "message": f"Post '{title}' created successfully!",
                "status": status
            }
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error: {e.response.status_code} - {e.response.text}"
            logger.error(f"❌ Failed to create post: {error_msg}")
            return {
                "success": False,
                "message": error_msg,
                "error": str(e)
            }
        except Exception as e:
            logger.error(f"❌ Unexpected error creating post: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to create post: {str(e)}",
                "error": str(e)
            }
    
    async def update_post(
        self,
        post_id: int,
        title: Optional[str] = None,
        content: Optional[str] = None,
        excerpt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Обновить существующий WordPress пост
        
        Args:
            post_id: ID поста для обновления
            title: Новый заголовок (опционально)
            content: Новое содержимое (опционально)
            excerpt: Новое описание (опционально)
        
        Returns:
            Dict с результатом операции
        """
        try:
            logger.info(f"Updating WordPress post ID: {post_id}")
            
            data = {}
            if title is not None:
                data["title"] = title
            if content is not None:
                data["content"] = content
            if excerpt is not None:
                data["excerpt"] = excerpt
            
            if not data:
                return {
                    "success": False,
                    "message": "No fields provided for update"
                }
            
            response = await self.client.post(
                f"{self.api_url}/posts/{post_id}",
                json=data
            )
            response.raise_for_status()
            
            post_data = response.json()
            post_url = post_data.get('link')
            
            logger.info(f"✅ Post {post_id} updated successfully")
            
            return {
                "success": True,
                "post_id": post_id,
                "url": post_url,
                "message": f"Post {post_id} updated successfully!",
                "updated_fields": list(data.keys())
            }
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error: {e.response.status_code} - {e.response.text}"
            logger.error(f"❌ Failed to update post {post_id}: {error_msg}")
            return {
                "success": False,
                "message": error_msg,
                "error": str(e)
            }
        except Exception as e:
            logger.error(f"❌ Unexpected error updating post {post_id}: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to update post: {str(e)}",
                "error": str(e)
            }
    
    async def get_posts(
        self,
        per_page: int = 10,
        page: int = 1
    ) -> Dict[str, Any]:
        """
        Получить список WordPress постов
        
        Args:
            per_page: Количество постов на страницу (1-100)
            page: Номер страницы
        
        Returns:
            Dict со списком постов
        """
        try:
            logger.info(f"Getting WordPress posts: page {page}, per_page {per_page}")
            
            params = {
                "per_page": min(max(per_page, 1), 100),
                "page": max(page, 1)
            }
            
            response = await self.client.get(
                f"{self.api_url}/posts",
                params=params
            )
            response.raise_for_status()
            
            posts_data = response.json()
            
            # Формируем упрощённый список постов
            posts = []
            for post in posts_data:
                posts.append({
                    "id": post.get('id'),
                    "title": post.get('title', {}).get('rendered', ''),
                    "url": post.get('link'),
                    "status": post.get('status'),
                    "date": post.get('date'),
                    "excerpt": post.get('excerpt', {}).get('rendered', '')[:200]
                })
            
            logger.info(f"✅ Retrieved {len(posts)} posts")
            
            return {
                "success": True,
                "posts": posts,
                "count": len(posts),
                "page": page,
                "per_page": per_page,
                "message": f"Retrieved {len(posts)} posts"
            }
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error: {e.response.status_code} - {e.response.text}"
            logger.error(f"❌ Failed to get posts: {error_msg}")
            return {
                "success": False,
                "message": error_msg,
                "error": str(e)
            }
        except Exception as e:
            logger.error(f"❌ Unexpected error getting posts: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to get posts: {str(e)}",
                "error": str(e)
            }
    
    async def delete_post(self, post_id: int) -> Dict[str, Any]:
        """
        Удалить WordPress пост
        
        Args:
            post_id: ID поста для удаления
        
        Returns:
            Dict с результатом операции
        """
        try:
            logger.info(f"Deleting WordPress post ID: {post_id}")
            
            response = await self.client.delete(
                f"{self.api_url}/posts/{post_id}",
                params={"force": True}  # Полное удаление, а не в корзину
            )
            response.raise_for_status()
            
            logger.info(f"✅ Post {post_id} deleted successfully")
            
            return {
                "success": True,
                "post_id": post_id,
                "message": f"Post {post_id} deleted successfully!"
            }
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error: {e.response.status_code} - {e.response.text}"
            logger.error(f"❌ Failed to delete post {post_id}: {error_msg}")
            return {
                "success": False,
                "message": error_msg,
                "error": str(e)
            }
        except Exception as e:
            logger.error(f"❌ Unexpected error deleting post {post_id}: {str(e)}")
            return {
                "success": False,
                "message": f"Failed to delete post: {str(e)}",
                "error": str(e)
            }
    
    async def close(self):
        """Закрыть HTTP клиент"""
        await self.client.aclose()
        logger.info("WordPress MCP client closed")

# ==========================================
# GLOBAL INSTANCES
# ==========================================
wp_client: Optional[WordPressMCP] = None
mcp_server = Server(SERVER_NAME)

# ==========================================
# MCP SERVER SETUP
# ==========================================
@mcp_server.list_tools()
async def list_tools() -> List[Tool]:
    """Список доступных MCP инструментов"""
    return [
        Tool(
            name="create_post",
            description="Create a new WordPress post on your site",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Post title"
                    },
                    "content": {
                        "type": "string",
                        "description": "Post content in HTML format"
                    },
                    "excerpt": {
                        "type": "string",
                        "description": "Post excerpt/summary (optional)",
                        "default": ""
                    },
                    "status": {
                        "type": "string",
                        "enum": ["publish", "draft", "private"],
                        "description": "Post status",
                        "default": "publish"
                    }
                },
                "required": ["title", "content"]
            }
        ),
        Tool(
            name="update_post",
            description="Update an existing WordPress post",
            inputSchema={
                "type": "object",
                "properties": {
                    "post_id": {
                        "type": "integer",
                        "description": "ID of the post to update"
                    },
                    "title": {
                        "type": "string",
                        "description": "New post title (optional)"
                    },
                    "content": {
                        "type": "string",
                        "description": "New post content in HTML (optional)"
                    },
                    "excerpt": {
                        "type": "string",
                        "description": "New post excerpt (optional)"
                    }
                },
                "required": ["post_id"]
            }
        ),
        Tool(
            name="get_posts",
            description="Get a list of WordPress posts from your site",
            inputSchema={
                "type": "object",
                "properties": {
                    "per_page": {
                        "type": "integer",
                        "description": "Number of posts to retrieve (1-100)",
                        "minimum": 1,
                        "maximum": 100,
                        "default": 10
                    },
                    "page": {
                        "type": "integer",
                        "description": "Page number",
                        "minimum": 1,
                        "default": 1
                    }
                }
            }
        ),
        Tool(
            name="delete_post",
            description="Delete a WordPress post permanently",
            inputSchema={
                "type": "object",
                "properties": {
                    "post_id": {
                        "type": "integer",
                        "description": "ID of the post to delete"
                    }
                },
                "required": ["post_id"]
            }
        )
    ]

@mcp_server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    """Обработка вызова MCP инструмента"""
    logger.info(f"Tool called: {name} with args: {arguments}")
    
    if wp_client is None:
        error_result = {
            "success": False,
            "message": "WordPress client not initialized"
        }
        return [TextContent(type="text", text=json.dumps(error_result, indent=2))]
    
    result = None
    
    try:
        if name == "create_post":
            result = await wp_client.create_post(
                title=arguments["title"],
                content=arguments["content"],
                excerpt=arguments.get("excerpt", ""),
                status=arguments.get("status", "publish")
            )
        
        elif name == "update_post":
            result = await wp_client.update_post(
                post_id=arguments["post_id"],
                title=arguments.get("title"),
                content=arguments.get("content"),
                excerpt=arguments.get("excerpt")
            )
        
        elif name == "get_posts":
            result = await wp_client.get_posts(
                per_page=arguments.get("per_page", 10),
                page=arguments.get("page", 1)
            )
        
        elif name == "delete_post":
            result = await wp_client.delete_post(
                post_id=arguments["post_id"]
            )
        
        else:
            result = {
                "success": False,
                "message": f"Unknown tool: {name}"
            }
        
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    except Exception as e:
        logger.error(f"Error executing tool {name}: {str(e)}")
        error_result = {
            "success": False,
            "message": f"Error executing {name}: {str(e)}"
        }
        return [TextContent(type="text", text=json.dumps(error_result, indent=2))]

# ==========================================
# FASTAPI APPLICATION
# ==========================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager для FastAPI приложения"""
    global wp_client
    
    # Startup
    logger.info("🚀 Starting WordPress MCP SSE Server...")
    wp_client = WordPressMCP(WORDPRESS_URL, WORDPRESS_USERNAME, WORDPRESS_PASSWORD)
    logger.info(f"✅ Server started on http://0.0.0.0:8000")
    
    yield
    
    # Shutdown
    logger.info("⏹️  Shutting down WordPress MCP SSE Server...")
    if wp_client:
        await wp_client.close()
    logger.info("✅ Server stopped")

app = FastAPI(
    title=SERVER_NAME,
    version=SERVER_VERSION,
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# ENDPOINTS
# ==========================================

@app.get("/")
async def root():
    """Информация о сервере"""
    tools = await list_tools()
    return {
        "name": SERVER_NAME,
        "version": SERVER_VERSION,
        "protocol": "MCP over SSE",
        "wordpress_url": WORDPRESS_URL,
        "endpoints": {
            "info": "/",
            "health": "/health",
            "sse": "/sse",
            "mcp": "/mcp"
        },
        "tools": [
            {
                "name": tool.name,
                "description": tool.description
            }
            for tool in tools
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "wordpress-mcp-sse-server",
        "version": SERVER_VERSION
    }

@app.get("/sse")
async def sse_endpoint(request: Request):
    """
    SSE endpoint для ChatGPT
    Отправляет endpoint URL и heartbeat сообщения
    """
    logger.info("SSE connection established")
    
    async def event_generator():
        # Отправляем endpoint URL
        endpoint_data = {
            "url": "http://localhost:8000/mcp"  # ChatGPT будет использовать этот URL
        }
        yield {
            "event": "endpoint",
            "data": json.dumps(endpoint_data)
        }
        
        # Heartbeat цикл
        try:
            while True:
                if await request.is_disconnected():
                    logger.info("SSE client disconnected")
                    break
                
                # Отправляем heartbeat каждые 15 секунд
                heartbeat_data = {"status": "alive"}
                yield {
                    "event": "heartbeat",
                    "data": json.dumps(heartbeat_data)
                }
                
                await asyncio.sleep(15)
        
        except Exception as e:
            logger.error(f"SSE error: {str(e)}")
    
    return EventSourceResponse(
        event_generator(),
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )

@app.post("/mcp")
async def mcp_endpoint(request: Request):
    """
    MCP JSON-RPC endpoint
    Обрабатывает все MCP запросы от ChatGPT
    """
    try:
        body = await request.json()
        logger.info(f"MCP request: {body.get('method')}")
        
        method = body.get("method")
        params = body.get("params", {})
        request_id = body.get("id", 1)
        
        # Initialize
        if method == "initialize":
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "protocolVersion": MCP_PROTOCOL_VERSION,
                    "capabilities": {
                        "tools": {}
                    },
                    "serverInfo": {
                        "name": SERVER_NAME,
                        "version": SERVER_VERSION
                    }
                }
            }
            return JSONResponse(content=response)
        
        # List tools
        elif method == "tools/list":
            tools = await list_tools()
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "tools": [
                        {
                            "name": tool.name,
                            "description": tool.description,
                            "inputSchema": tool.inputSchema
                        }
                        for tool in tools
                    ]
                }
            }
            return JSONResponse(content=response)
        
        # Call tool
        elif method == "tools/call":
            tool_name = params.get("name")
            tool_arguments = params.get("arguments", {})
            
            result = await call_tool(tool_name, tool_arguments)
            
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [
                        {
                            "type": content.type,
                            "text": content.text
                        }
                        for content in result
                    ]
                }
            }
            return JSONResponse(content=response)
        
        # Unknown method
        else:
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32601,
                    "message": f"Method not found: {method}"
                }
            }
            return JSONResponse(content=response, status_code=400)
    
    except Exception as e:
        logger.error(f"MCP endpoint error: {str(e)}")
        response = {
            "jsonrpc": "2.0",
            "id": body.get("id", 1) if 'body' in locals() else 1,
            "error": {
                "code": -32603,
                "message": f"Internal error: {str(e)}"
            }
        }
        return JSONResponse(content=response, status_code=500)

# ==========================================
# MAIN
# ==========================================
if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info(f"🚀 Starting {SERVER_NAME} v{SERVER_VERSION}")
    logger.info(f"📍 WordPress URL: {WORDPRESS_URL}")
    logger.info(f"🔧 MCP Protocol: {MCP_PROTOCOL_VERSION}")
    logger.info("=" * 50)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

