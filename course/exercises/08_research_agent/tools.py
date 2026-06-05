"""Инструменты для агента-исследователя."""
import re
import urllib.request
from datetime import datetime


def web_search(query: str, num_results: int = 3) -> list[dict]:
    """
    Симуляция поиска. Замени на реальный API (SerpApi, Tavily, DuckDuckGo).
    """
    # Заглушка — в реальности вызываем поисковый API
    return [
        {
            "title": f"Результат {i+1} для '{query}'",
            "url": f"https://example.com/result-{i+1}",
            "snippet": f"Информация по запросу '{query}': краткое описание результата {i+1}..."
        }
        for i in range(min(num_results, 5))
    ]


def read_webpage(url: str) -> str:
    """Читает текстовое содержимое страницы."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as response:
            html = response.read().decode("utf-8", errors="ignore")
        text = re.sub(r"<[^>]+>", " ", html)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:5000]
    except Exception as e:
        return f"Ошибка при чтении {url}: {e}"


def save_note(title: str, content: str) -> str:
    """Сохраняет заметку в файл."""
    filename = f"note_{datetime.now().strftime('%H%M%S')}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n{content}")
    return f"Сохранено: {filename}"


def get_current_date() -> str:
    """Текущая дата."""
    return datetime.now().strftime("%d %B %Y")


TOOL_SCHEMAS = [
    {
        "name": "web_search",
        "description": "Поиск информации в интернете. Для актуальных данных, новостей, фактов.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Поисковый запрос"},
                "num_results": {"type": "integer", "description": "Кол-во результатов (1-5)", "default": 3}
            },
            "required": ["query"]
        }
    },
    {
        "name": "read_webpage",
        "description": "Читает содержимое веб-страницы по URL.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL страницы"}
            },
            "required": ["url"]
        }
    },
    {
        "name": "save_note",
        "description": "Сохраняет важную информацию для дальнейшего использования.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Заголовок"},
                "content": {"type": "string", "description": "Содержимое"}
            },
            "required": ["title", "content"]
        }
    },
    {
        "name": "get_current_date",
        "description": "Возвращает текущую дату.",
        "input_schema": {"type": "object", "properties": {}}
    }
]

TOOL_FUNCTIONS = {
    "web_search": web_search,
    "read_webpage": read_webpage,
    "save_note": save_note,
    "get_current_date": get_current_date,
}
