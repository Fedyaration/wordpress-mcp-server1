# Примеры использования WordPress MCP Server

Этот файл содержит практические примеры использования WordPress MCP сервера через ChatGPT и другие интерфейсы.

## 📱 Примеры в ChatGPT

### Пример 1: Создание статьи с нуля

**Запрос пользователя:**
```
Напиши статью про Model Context Protocol на 500 слов и опубликуй на моём WordPress сайте
```

**Что делает ChatGPT:**
1. Генерирует статью про MCP
2. Форматирует в HTML
3. Использует инструмент `create_post`
4. Публикует на ваш сайт

**Ответ ChatGPT:**
```
Я создал и опубликовал статью "Model Context Protocol: Революция в AI интеграции" 
на вашем WordPress сайте!

📝 Заголовок: Model Context Protocol: Революция в AI интеграции
🔗 URL: https://your-site.com/model-context-protocol/
✅ Статус: Опубликовано
📊 ID поста: 125

Статья содержит 523 слова и охватывает:
- Что такое MCP
- Преимущества использования
- Примеры применения
- Будущее протокола
```

---

### Пример 2: Создание черновика

**Запрос пользователя:**
```
Создай черновик статьи про Python для начинающих, но не публикуй пока
```

**Ответ ChatGPT:**
```
Создал черновик статьи "Python для начинающих: Первые шаги в программировании"

📝 Статус: Черновик (не опубликовано)
🔗 Редактировать: https://your-site.com/wp-admin/post.php?post=126&action=edit
📊 ID: 126

Когда будете готовы опубликовать, скажите мне и я изменю статус на "publish".
```

---

### Пример 3: Получение списка постов

**Запрос пользователя:**
```
Покажи мне последние 5 постов с моего WordPress сайта
```

**Ответ ChatGPT:**
```
Вот последние 5 постов на вашем сайте:

1. "Model Context Protocol: Революция в AI интеграции"
   📅 31 октября 2025
   🔗 https://your-site.com/model-context-protocol/
   ✅ Опубликовано

2. "Python для начинающих: Первые шаги"
   📅 30 октября 2025
   🔗 https://your-site.com/python-beginners/
   📝 Черновик

3. "10 трендов AI в 2025 году"
   📅 29 октября 2025
   🔗 https://your-site.com/ai-trends-2025/
   ✅ Опубликовано

4. "Как создать ChatGPT плагин"
   📅 28 октября 2025
   🔗 https://your-site.com/chatgpt-plugin/
   ✅ Опубликовано

5. "Введение в машинное обучение"
   📅 27 октября 2025
   🔗 https://your-site.com/intro-ml/
   ✅ Опубликовано
```

---

### Пример 4: Обновление существующего поста

**Запрос пользователя:**
```
Обнови пост с ID 125, добавь в конец секцию "Заключение" с призывом попробовать MCP
```

**Ответ ChatGPT:**
```
Пост обновлён! ✅

📝 ID: 125
🔗 URL: https://your-site.com/model-context-protocol/

Добавил секцию "Заключение" с призывом к действию:
- Преимущества внедрения MCP
- Ссылки на ресурсы
- Призыв начать использовать протокол
```

---

### Пример 5: Массовое создание контента

**Запрос пользователя:**
```
Создай 3 статьи про AI:
1. Что такое Large Language Models
2. Разница между GPT-3 и GPT-4
3. Будущее AI ассистентов
Каждая статья по 300 слов. Первую опубликуй, остальные сделай черновиками.
```

**Ответ ChatGPT:**
```
Создал все 3 статьи! 📚

1. ✅ "Large Language Models: Революция в NLP"
   - Статус: Опубликовано
   - URL: https://your-site.com/llm-revolution/
   - ID: 127

2. 📝 "GPT-3 vs GPT-4: Что нового?"
   - Статус: Черновик
   - ID: 128

3. 📝 "Будущее AI ассистентов: Прогнозы на 2030"
   - Статус: Черновик
   - ID: 129

Все черновики можно просмотреть в WordPress админке.
```

---

### Пример 6: Удаление поста

**Запрос пользователя:**
```
Удали пост с ID 126, он мне больше не нужен
```

**Ответ ChatGPT:**
```
Пост с ID 126 удалён успешно! 🗑️

⚠️ Внимание: пост удалён навсегда (не в корзину).
Восстановить его будет невозможно.
```

---

### Пример 7: Комплексная задача

**Запрос пользователя:**
```
1. Посмотри мои последние посты
2. Найди пост про Python
3. Обнови его: добавь секцию "Полезные ресурсы" со ссылками
4. Потом создай новый пост про Django с отсылкой к первому посту
```

**Ответ ChatGPT:**
```
Выполнено! ✅

Шаг 1: Получил список постов
Шаг 2: Нашёл пост "Python для начинающих" (ID: 126)
Шаг 3: Обновил пост, добавил секцию "Полезные ресурсы":
   - python.org
   - realpython.com
   - pythontutor.com
Шаг 4: Создал новый пост "Django: Веб-фреймворк для Python разработчиков"
   - URL: https://your-site.com/django-framework/
   - Включил ссылку на пост про Python (ID: 126)
   - Статус: Опубликовано
   - ID: 130
```

---

## 🐍 Примеры через Python (OpenAI Agents SDK)

### Установка
```bash
pip install openai-agents
```

### Пример 1: Создание поста
```python
from openai_agents import Agent

# Инициализация агента с MCP сервером
agent = Agent(
    name="WordPress Agent",
    mcp_servers=[
        {
            "url": "https://your-url.trycloudflare.com/sse",
            "type": "sse"
        }
    ]
)

# Создать пост
response = agent.run(
    "Create a blog post about AI with title 'Artificial Intelligence in 2025' "
    "and 300 words of content"
)
print(response)
```

### Пример 2: Получение и обработка постов
```python
# Получить последние посты
response = agent.run("Get the last 10 posts from my WordPress site")
print(response)

# Обновить конкретный пост
response = agent.run("Update post ID 125 and add a new section about security")
print(response)
```

---

## 🔧 Примеры через curl (прямые HTTP запросы)

### Пример 1: Создать пост

```bash
curl -X POST https://your-url.trycloudflare.com/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "create_post",
      "arguments": {
        "title": "Test Post from curl",
        "content": "<p>This is a test post created via curl and MCP!</p><p>It works great!</p>",
        "status": "draft"
      }
    }
  }'
```

**Ответ:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\n  \"success\": true,\n  \"post_id\": 131,\n  \"url\": \"https://your-site.com/test-post-curl/\",\n  \"message\": \"Post 'Test Post from curl' created successfully!\",\n  \"status\": \"draft\"\n}"
      }
    ]
  }
}
```

---

### Пример 2: Получить список постов

```bash
curl -X POST https://your-url.trycloudflare.com/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
      "name": "get_posts",
      "arguments": {
        "per_page": 5,
        "page": 1
      }
    }
  }'
```

---

### Пример 3: Обновить пост

```bash
curl -X POST https://your-url.trycloudflare.com/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "update_post",
      "arguments": {
        "post_id": 131,
        "content": "<p>Updated content!</p><p>This post was updated via curl.</p>"
      }
    }
  }'
```

---

### Пример 4: Удалить пост

```bash
curl -X POST https://your-url.trycloudflare.com/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
      "name": "delete_post",
      "arguments": {
        "post_id": 131
      }
    }
  }'
```

---

### Пример 5: Получить список доступных инструментов

```bash
curl -X POST https://your-url.trycloudflare.com/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/list",
    "params": {}
  }'
```

---

## 💡 Продвинутые сценарии использования

### Сценарий 1: Автоматическая публикация новостей

**Промпт для ChatGPT:**
```
Каждый день в 9:00 проверяй новости по AI из RSS лент, создавай краткий обзор 
на 200 слов и публикуй на мой WordPress сайт с тегом "daily-ai-news"
```

### Сценарий 2: Миграция контента

**Промпт для ChatGPT:**
```
У меня есть 50 статей в Google Docs. Я буду давать тебе ссылки по одной.
Для каждой статьи:
1. Прочитай содержимое
2. Конвертируй в HTML
3. Создай пост на WordPress
4. Отправь мне ссылку на опубликованный пост
```

### Сценарий 3: A/B тестирование заголовков

**Промпт для ChatGPT:**
```
Возьми мой пост с ID 125, создай 3 варианта заголовка и опубликуй их 
как отдельные черновики. Я выберу лучший.
```

### Сценарий 4: Автоматическое обновление старых постов

**Промпт для ChatGPT:**
```
Найди все мои посты старше 1 года. Для каждого:
1. Проверь актуальность информации
2. Обнови устаревшие данные
3. Добавь секцию "Обновлено в 2025"
4. Сохрани изменения
```

---

## 🎯 Практические кейсы

### Кейс 1: Блог разработчика

**Задача:** Публиковать туториалы по программированию

**Команды:**
```
1. "Создай туториал про FastAPI на 800 слов с примерами кода"
2. "Добавь в конце секцию с ссылками на GitHub репозитории"
3. "Опубликуй с тегами: python, fastapi, tutorial"
```

---

### Кейс 2: Новостной сайт

**Задача:** Быстро публиковать новости

**Команды:**
```
1. "Получи последние новости про Tesla из интернета"
2. "Напиши новость на 150 слов"
3. "Опубликуй на WordPress с категорией 'Tech News'"
```

---

### Кейс 3: Маркетинговый блог

**Задача:** Создать серию постов

**Команды:**
```
1. "Создай 5 постов про email маркетинг"
2. "Каждый пост 500 слов"
3. "Первый опубликуй сегодня, остальные сделай черновиками"
4. "Добавь внутренние ссылки между постами"
```

---

## 📊 Мониторинг и аналитика

### Получить статистику постов

```bash
# Через curl
curl -X POST https://your-url.trycloudflare.com/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 6,
    "method": "tools/call",
    "params": {
      "name": "get_posts",
      "arguments": {
        "per_page": 100,
        "page": 1
      }
    }
  }' | jq '.result.content[0].text | fromjson | .posts | length'
```

---

## 🔐 Безопасные практики

### ❌ НЕ ДЕЛАЙТЕ ТАК:

```python
# Плохо: храним пароль в коде
WORDPRESS_PASSWORD = "my_password_123"
```

### ✅ ДЕЛАЙТЕ ТАК:

```python
# Хорошо: используем переменные окружения
import os
WORDPRESS_PASSWORD = os.getenv("WP_APP_PASSWORD")
```

```bash
# В .bashrc или .zshrc
export WP_APP_PASSWORD="your_secure_app_password"
```

---

## 🐛 Отладка

### Включить подробное логирование

Измените в `mcp_sse_server.py`:

```python
logging.basicConfig(
    level=logging.DEBUG,  # Было: INFO
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Смотреть логи в реальном времени

```bash
sudo journalctl -u wordpress-mcp-server -f
```

---

## 🎓 Обучающие примеры

### Начинающий уровень

```
"Создай пост с заголовком Hello World и текстом This is my first post"
```

### Средний уровень

```
"Создай статью про Python на 500 слов, добавь примеры кода, сделай её черновиком"
```

### Продвинутый уровень

```
"Возьми мои последние 10 постов, проанализируй их темы, создай новый пост 
про тему, которую я ещё не освещал, с перекрёстными ссылками на релевантные 
посты, и опубликуй его"
```

---

**Готово! Теперь вы знаете все возможности WordPress MCP Server! 🚀**

Для вопросов и поддержки смотрите README.md

