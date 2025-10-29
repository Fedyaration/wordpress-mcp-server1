# Примеры использования WordPress MCP Server

## В ChatGPT

### Пример 1: Создание статьи

```
Пользователь: Напиши статью про Model Context Protocol на 500 слов и опубликуй на моём сайте

ChatGPT: Создаю статью про MCP...

[Использует инструмент create_post]

Статья "Model Context Protocol: Революция в AI интеграции" опубликована!
URL: https://your-site.com/mcp-protocol/
```

### Пример 2: Получение последних постов

```
Пользователь: Покажи мне последние 5 постов с моего сайта

ChatGPT: [Использует инструмент get_posts]

Вот ваши последние посты:
1. "Model Context Protocol..." - https://your-site.com/mcp/
2. "AI Revolution" - https://your-site.com/ai-revolution/
...
```

### Пример 3: Обновление поста

```
Пользователь: Обнови пост с ID 123, добавь в конец "P.S. Обновлено 2025"

ChatGPT: [Использует инструмент update_post]

Пост обновлён успешно!
```

### Пример 4: Создание черновика

```
Пользователь: Создай черновик статьи про Python, не публикуй

ChatGPT: [Использует create_post со status="draft"]

Черновик создан! ID: 124
```

## Через Python (OpenAI Agent SDK)

```python
from openai_agents import Agent

agent = Agent(
    name="WordPress Agent",
    mcp_servers=[
        {"url": "https://your-url.trycloudflare.com/sse", "type": "sse"}
    ]
)

# Создать пост
response = agent.run("Create a post about AI with title 'AI Future'")
print(response)
```

## Через curl (прямые HTTP запросы)

```bash
# Создать пост
curl -X POST https://your-url.trycloudflare.com/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "create_post",
      "arguments": {
        "title": "Test Post",
        "content": "<p>This is a test</p>",
        "status": "draft"
      }
    }
  }'

# Получить посты
curl -X POST https://your-url.trycloudflare.com/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
      "name": "get_posts",
      "arguments": {
        "per_page": 5
      }
    }
  }'
```

