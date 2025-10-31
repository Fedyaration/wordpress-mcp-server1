# 🚀 Quick Start Guide

Быстрое руководство по развертыванию WordPress MCP Server за 5 минут.

## Предварительные требования

- Ubuntu Server 20.04+ (или любой Linux с systemd)
- Python 3.10+
- Root или sudo доступ
- WordPress сайт с REST API

## Установка за 5 шагов

### 1. Клонируйте репозиторий

```bash
git clone https://github.com/YOUR-USERNAME/wordpress-mcp-server.git
cd wordpress-mcp-server
```

### 2. Настройте WordPress credentials

```bash
nano mcp_sse_server.py
```

Измените строки 32-34:
```python
WORDPRESS_URL = "https://your-wordpress-site.com/"
WORDPRESS_USERNAME = "your-username"
WORDPRESS_PASSWORD = "your-app-password"  # Application Password!
```

> **💡 Как получить Application Password в WordPress:**
> 1. WordPress Admin → Users → Profile
> 2. Найдите "Application Passwords"
> 3. Введите имя "MCP Server" → Add New
> 4. Скопируйте сгенерированный пароль

### 3. Запустите автоустановку

```bash
chmod +x install.sh
sudo ./install.sh
```

Скрипт автоматически:
- ✅ Установит все зависимости
- ✅ Создаст Python окружение
- ✅ Запустит MCP сервер как systemd сервис
- ✅ Установит Cloudflare Tunnel для HTTPS
- ✅ Выдаст HTTPS URL для ChatGPT

### 4. Получите HTTPS URL

После установки скопируйте URL из вывода:
```
🌐 Your HTTPS URL (for ChatGPT):
https://abc-123-xyz.trycloudflare.com
```

Или получите позже:
```bash
cat /root/cloudflared.log | grep "https://"
```

### 5. Подключите к ChatGPT

1. Откройте ChatGPT (web или app)
2. **Settings** → **Connectors** → **New Connector**
3. Заполните:
   - **Name:** WordPress MCP
   - **URL:** `https://your-url.trycloudflare.com/sse`
   - **Auth:** No authentication
4. Нажмите **Save**

## ✅ Готово!

Теперь протестируйте:

```
Напиши статью про AI на 300 слов и опубликуй на моём WordPress сайте
```

ChatGPT автоматически создаст и опубликует пост!

## 🔧 Управление

```bash
# Статус сервера
sudo systemctl status wordpress-mcp-server

# Логи в реальном времени
sudo journalctl -u wordpress-mcp-server -f

# Перезапуск
sudo systemctl restart wordpress-mcp-server

# Получить HTTPS URL снова
cat /root/cloudflared.log | grep "https://"
```

## 🆘 Проблемы?

### Сервер не запускается
```bash
sudo journalctl -u wordpress-mcp-server -n 50
```

### ChatGPT не подключается
```bash
# Проверьте туннель
curl https://your-url.trycloudflare.com/health
```

### 401 ошибка
Проверьте WordPress credentials в `mcp_sse_server.py`

## 📚 Больше информации

- [README.md](README.md) - Полная документация
- [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md) - Примеры использования

---

**Вопросы?** Откройте issue на GitHub!

