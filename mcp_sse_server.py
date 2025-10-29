#!/usr/bin/env python3
"""
WordPress MCP SSE Server for OpenAI and ChatGPT
Allows ChatGPT to manage WordPress posts through MCP protocol
"""

import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager
from typing import Any, Dict, Optional

import httpx
import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sse_starlette.sse import EventSourceResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ===========================================
# CONFIGURATION
# ===========================================
WORDPRESS_URL = os.getenv("WORDPRESS_URL", "https://your-wordpress-site.com/")
WORDPRESS_USERNAME = os.getenv("WORDPRESS_USERNAME", "your-username")
WORDPRESS_PASSWORD = os.getenv("WORDPRESS_PASSWORD", "your-password")

# Ensure URL ends with /
if not WORDPRESS_URL.endswith('/'):
    WORDPRESS_URL += '/'


# ===========================================
# WordPress MCP Client
# ===========================================
class WordPressMCP:
    """WordPress client for MCP operations"""
    
    def __init__(self):
        """Initialize WordPress client with authentication"""
        self.base_url = WORDPRESS_URL
        self.auth = (WORDPRESS_USERNAME, WORDPRESS_PASSWORD)
        self.client = httpx.AsyncClient(
            timeout=30.0,
            auth=self.auth,
            headers={"Content-Type": "application/json"}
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
        Create a new WordPress post
        
        Args:
            title: Post title
            content: Post content (HTML)
            excerpt: Post excerpt
            status: Post status (publish, draft, private)
        
        Returns:
            Dict with success, post_id, url, message
        """
        try:
            logger.info(f"Creating WordPress post: {title}")
            
            endpoint = f"{self.base_url}wp-json/wp/v2/posts"
            data = {
                "title": title,
                "content": content,
                "excerpt": excerpt,
                "status": status
            }
            
            response = await self.client.post(endpoint, json=data)
            response.raise_for_status()
            
            post_data = response.json()
            post_id = post_data.get("id")
            post_url = post_data.get("link", "")
            
            logger.info(f"Post created successfully: ID={post_id}")
            
            return {
                "success": True,
                "post_id": post_id,
                "url": post_url,
                "message": f"Post '{title}' created successfully with ID {post_id}"
            }
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error creating post: {e.response.status_code} - {e.response.text}"
            logger.error(error_msg)
            return {
                "success": False,
                "post_id": None,
                "url": "",
                "message": error_msg
            }
        except Exception as e:
            error_msg = f"Error creating post: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "post_id": None,
                "url": "",
                "message": error_msg
            }
    
    async def update_post(
        self,
        post_id: int,
        title: Optional[str] = None,
        content: Optional[str] = None,
        excerpt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Update an existing WordPress post
        
        Args:
            post_id: Post ID to update
            title: New post title (optional)
            content: New post content (optional)
            excerpt: New post excerpt (optional)
        
        Returns:
            Dict with success, post_id, url, message
        """
        try:
            logger.info(f"Updating WordPress post: {post_id}")
            
            endpoint = f"{self.base_url}wp-json/wp/v2/posts/{post_id}"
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
                    "post_id": post_id,
                    "url": "",
                    "message": "No update data provided"
                }
            
            response = await self.client.post(endpoint, json=data)
            response.raise_for_status()
            
            post_data = response.json()
            post_url = post_data.get("link", "")
            
            logger.info(f"Post updated successfully: ID={post_id}")
            
            return {
                "success": True,
                "post_id": post_id,
                "url": post_url,
                "message": f"Post {post_id} updated successfully"
            }
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error updating post: {e.response.status_code} - {e.response.text}"
            logger.error(error_msg)
            return {
                "success": False,
                "post_id": post_id,
                "url": "",
                "message": error_msg
            }
        except Exception as e:
            error_msg = f"Error updating post: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "post_id": post_id,
                "url": "",
                "message": error_msg
            }
    
    async def get_posts(
        self,
        per_page: int = 10,
        page: int = 1
    ) -> Dict[str, Any]:
        """
        Get list of WordPress posts
        
        Args:
            per_page: Number of posts per page (1-100)
            page: Page number
        
        Returns:
            Dict with success, posts, count, message
        """
        try:
            logger.info(f"Getting WordPress posts: per_page={per_page}, page={page}")
            
            # Clamp per_page to valid range
            per_page = max(1, min(100, per_page))
            
            endpoint = f"{self.base_url}wp-json/wp/v2/posts"
            params = {
                "per_page": per_page,
                "page": page
            }
            
            response = await self.client.get(endpoint, params=params)
            response.raise_for_status()
            
            posts_data = response.json()
            
            # Extract relevant post information
            posts = []
            for post in posts_data:
                posts.append({
                    "id": post.get("id"),
                    "title": post.get("title", {}).get("rendered", ""),
                    "url": post.get("link", ""),
                    "status": post.get("status", ""),
                    "date": post.get("date", ""),
                    "excerpt": post.get("excerpt", {}).get("rendered", "")
                })
            
            logger.info(f"Retrieved {len(posts)} posts")
            
            return {
                "success": True,
                "posts": posts,
                "count": len(posts),
                "message": f"Retrieved {len(posts)} posts"
            }
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error getting posts: {e.response.status_code} - {e.response.text}"
            logger.error(error_msg)
            return {
                "success": False,
                "posts": [],
                "count": 0,
                "message": error_msg
            }
        except Exception as e:
            error_msg = f"Error getting posts: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "posts": [],
                "count": 0,
                "message": error_msg
            }
    
    async def delete_post(self, post_id: int) -> Dict[str, Any]:
        """
        Delete a WordPress post
        
        Args:
            post_id: Post ID to delete
        
        Returns:
            Dict with success, post_id, message
        """
        try:
            logger.info(f"Deleting WordPress post: {post_id}")
            
            endpoint = f"{self.base_url}wp-json/wp/v2/posts/{post_id}"
            
            response = await self.client.delete(endpoint)
            response.raise_for_status()
            
            logger.info(f"Post deleted successfully: ID={post_id}")
            
            return {
                "success": True,
                "post_id": post_id,
                "message": f"Post {post_id} deleted successfully"
            }
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error deleting post: {e.response.status_code} - {e.response.text}"
            logger.error(error_msg)
            return {
                "success": False,
                "post_id": post_id,
                "message": error_msg
            }
        except Exception as e:
            error_msg = f"Error deleting post: {str(e)}"
            logger.error(error_msg)
            return {
                "success": False,
                "post_id": post_id,
                "message": error_msg
            }
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
        logger.info("WordPress client closed")


# ===========================================
# Global WordPress client
# ===========================================
wp_client: Optional[WordPressMCP] = None


# ===========================================
# MCP Tools Definition
# ===========================================
MCP_TOOLS = [
    {
        "name": "create_post",
        "description": "Create a new WordPress post on your site",
        "inputSchema": {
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
                    "description": "Post excerpt",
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
    },
    {
        "name": "update_post",
        "description": "Update an existing WordPress post",
        "inputSchema": {
            "type": "object",
            "properties": {
                "post_id": {
                    "type": "integer",
                    "description": "Post ID to update"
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
    },
    {
        "name": "get_posts",
        "description": "Get list of WordPress posts",
        "inputSchema": {
            "type": "object",
            "properties": {
                "per_page": {
                    "type": "integer",
                    "description": "Number of posts per page (1-100)",
                    "default": 10,
                    "minimum": 1,
                    "maximum": 100
                },
                "page": {
                    "type": "integer",
                    "description": "Page number",
                    "default": 1,
                    "minimum": 1
                }
            }
        }
    },
    {
        "name": "delete_post",
        "description": "Delete a WordPress post",
        "inputSchema": {
            "type": "object",
            "properties": {
                "post_id": {
                    "type": "integer",
                    "description": "Post ID to delete"
                }
            },
            "required": ["post_id"]
        }
    }
]


# ===========================================
# FastAPI Application
# ===========================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for FastAPI app"""
    global wp_client
    
    # Startup
    logger.info("Starting WordPress MCP SSE Server...")
    wp_client = WordPressMCP()
    logger.info("WordPress client initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down WordPress MCP SSE Server...")
    if wp_client:
        await wp_client.close()
    logger.info("Server shutdown complete")


app = FastAPI(
    title="WordPress MCP SSE Server",
    description="MCP Server for WordPress management via OpenAI/ChatGPT",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===========================================
# Endpoints
# ===========================================

@app.get("/")
async def root():
    """Server information endpoint"""
    return {
        "name": "WordPress MCP SSE Server",
        "version": "1.0.0",
        "protocol": "MCP over SSE",
        "endpoints": {
            "health": "/health",
            "sse": "/sse",
            "mcp": "/mcp"
        },
        "tools": [tool["name"] for tool in MCP_TOOLS],
        "wordpress_url": WORDPRESS_URL
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "wordpress-mcp-sse-server",
        "wordpress_configured": bool(WORDPRESS_USERNAME != "your-username")
    }


@app.get("/sse")
async def sse_endpoint(request: Request):
    """
    SSE endpoint for ChatGPT/OpenAI
    Sends endpoint URL and heartbeats
    """
    logger.info("SSE connection established")
    
    async def event_generator():
        # Send endpoint URL
        mcp_url = str(request.base_url).rstrip('/') + '/mcp'
        yield {
            "event": "endpoint",
            "data": json.dumps({"url": mcp_url})
        }
        logger.info(f"Sent endpoint URL: {mcp_url}")
        
        # Send heartbeats every 15 seconds
        try:
            while True:
                await asyncio.sleep(15)
                yield {
                    "event": "heartbeat",
                    "data": json.dumps({
                        "status": "alive",
                        "timestamp": asyncio.get_event_loop().time()
                    })
                }
        except asyncio.CancelledError:
            logger.info("SSE connection closed")
            raise
    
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
    Handles initialize, tools/list, and tools/call methods
    """
    try:
        body = await request.json()
        logger.info(f"MCP request: method={body.get('method')}, id={body.get('id')}")
        
        method = body.get("method")
        request_id = body.get("id", 1)
        params = body.get("params", {})
        
        # Handle initialize
        if method == "initialize":
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "tools": {}
                    },
                    "serverInfo": {
                        "name": "wordpress-mcp-server",
                        "version": "1.0.0"
                    }
                }
            }
            logger.info("Initialized MCP connection")
            return JSONResponse(content=response)
        
        # Handle tools/list
        elif method == "tools/list":
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "tools": MCP_TOOLS
                }
            }
            logger.info(f"Listed {len(MCP_TOOLS)} tools")
            return JSONResponse(content=response)
        
        # Handle tools/call
        elif method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            
            logger.info(f"Calling tool: {tool_name} with args: {arguments}")
            
            # Call the appropriate WordPress method
            result = None
            if tool_name == "create_post":
                result = await wp_client.create_post(
                    title=arguments.get("title"),
                    content=arguments.get("content"),
                    excerpt=arguments.get("excerpt", ""),
                    status=arguments.get("status", "publish")
                )
            elif tool_name == "update_post":
                result = await wp_client.update_post(
                    post_id=arguments.get("post_id"),
                    title=arguments.get("title"),
                    content=arguments.get("content"),
                    excerpt=arguments.get("excerpt")
                )
            elif tool_name == "get_posts":
                result = await wp_client.get_posts(
                    per_page=arguments.get("per_page", 10),
                    page=arguments.get("page", 1)
                )
            elif tool_name == "delete_post":
                result = await wp_client.delete_post(
                    post_id=arguments.get("post_id")
                )
            else:
                result = {
                    "success": False,
                    "message": f"Unknown tool: {tool_name}"
                }
            
            logger.info(f"Tool execution result: success={result.get('success')}")
            
            # Format response
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(result, indent=2)
                        }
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
            logger.warning(f"Unknown method: {method}")
            return JSONResponse(content=response, status_code=400)
    
    except Exception as e:
        logger.error(f"Error processing MCP request: {str(e)}", exc_info=True)
        response = {
            "jsonrpc": "2.0",
            "id": body.get("id", 1) if 'body' in locals() else 1,
            "error": {
                "code": -32603,
                "message": f"Internal error: {str(e)}"
            }
        }
        return JSONResponse(content=response, status_code=500)


# ===========================================
# Main
# ===========================================
if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("WordPress MCP SSE Server")
    logger.info("=" * 60)
    logger.info(f"WordPress URL: {WORDPRESS_URL}")
    logger.info(f"Server starting on http://0.0.0.0:8000")
    logger.info("=" * 60)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

