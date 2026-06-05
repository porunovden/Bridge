# Модуль 08: Практика — строим агента с нуля

## Цель модуля

Собрать всё изученное в один рабочий проект — агента для анализа и резюмирования веб-страниц.

---

## 8.1 Что будем строить

**Research Assistant** — агент, который:
1. Принимает тему для исследования
2. Строит план поиска (Planning)
3. Ищет информацию (Tool Use)
4. Сохраняет промежуточные результаты (Memory)
5. Использует ReAct-цикл (Decision Making)
6. Создаёт финальный отчёт (Multi-step)

Это **реальный рабочий агент**, который демонстрирует все паттерны курса.

---

## 8.2 Структура проекта

```
exercises/
└── 08_research_agent/
    ├── agent.py          # Главный агент
    ├── tools.py          # Инструменты
    ├── memory.py         # Управление памятью
    ├── prompts.py        # Системные промпты
    └── main.py           # Точка входа
```

---

## 8.3 Шаг 1: Инструменты (`tools.py`)

```python
# exercises/08_research_agent/tools.py
import urllib.request
import json
import re
from datetime import datetime

def web_search(query: str, num_results: int = 3) -> list[dict]:
    """
    Симуляция поиска (в реальности — API DuckDuckGo, Serper или SerpApi).
    Для запуска замени на реальный API.
    """
    # Заглушка для демонстрации
    return [
        {
            "title": f"Результат {i+1} для '{query}'",
            "url": f"https://example.com/{i+1}",
            "snippet": f"Краткое описание результата {i+1} по запросу '{query}'..."
        }
        for i in range(num_results)
    ]

def read_webpage(url: str) -> str:
    """Читает содержимое веб-страницы."""
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            html = response.read().decode('utf-8', errors='ignore')
        # Простое удаление HTML-тегов
        text = re.sub(r'<[^>]+>', ' ', html)
        text = re.sub(r'\s+', ' ', text).strip()
        return text[:5000]  # Первые 5000 символов
    except Exception as e:
        return f"Ошибка при чтении {url}: {e}"

def save_note(title: str, content: str) -> str:
    """Сохраняет заметку в файл."""
    filename = f"notes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"# {title}\n\n{content}")
    return f"Заметка сохранена: {filename}"

def get_current_date() -> str:
    """Возвращает текущую дату."""
    return datetime.now().strftime("%d %B %Y")

# Схемы инструментов для Claude API
TOOL_SCHEMAS = [
    {
        "name": "web_search",
        "description": "Поиск информации в интернете. Используй для актуальных данных, новостей, фактов.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Поисковый запрос"},
                "num_results": {"type": "integer", "description": "Количество результатов (1-5)", "default": 3}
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
                "url": {"type": "string", "description": "URL страницы для чтения"}
            },
            "required": ["url"]
        }
    },
    {
        "name": "save_note",
        "description": "Сохраняет важную информацию в файл для дальнейшего использования.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Заголовок заметки"},
                "content": {"type": "string", "description": "Содержимое заметки"}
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

# Маппинг инструментов
TOOL_FUNCTIONS = {
    "web_search": web_search,
    "read_webpage": read_webpage,
    "save_note": save_note,
    "get_current_date": get_current_date,
}
```

---

## 8.4 Шаг 2: Промпты (`prompts.py`)

```python
# exercises/08_research_agent/prompts.py

SYSTEM_PROMPT = """Ты агент-исследователь. Твоя задача — проводить глубокое исследование на заданную тему.

## Твой рабочий процесс (ReAct):
1. ДУМАЙ: Что мне нужно найти? Какой следующий шаг?
2. ДЕЙСТВУЙ: Используй инструменты для сбора информации
3. НАБЛЮДАЙ: Анализируй полученные результаты
4. ПОВТОРИ: Пока не соберёшь достаточно данных

## Правила:
- Всегда обосновывай каждое действие
- Сохраняй важные факты с помощью save_note
- Проверяй актуальность данных через get_current_date
- Делай не менее 3 поисковых запросов перед финальным отчётом
- Финальный отчёт должен содержать: обзор, ключевые факты, выводы, источники

## Формат финального отчёта:
# Исследование: [тема]
## Обзор
[2-3 параграфа]
## Ключевые факты
- Факт 1
- Факт 2
...
## Выводы
[Твои выводы]
## Источники
[Список источников]"""

PLANNING_PROMPT = """Прежде чем начать исследование, составь план:

1. Разбей тему на 3-5 подвопросов
2. Для каждого подвопроса — поисковый запрос
3. Определи порядок поиска

Тема: {topic}

Составь план исследования."""
```

---

## 8.5 Шаг 3: Агент (`agent.py`)

```python
# exercises/08_research_agent/agent.py
from anthropic import Anthropic
from tools import TOOL_SCHEMAS, TOOL_FUNCTIONS
from prompts import SYSTEM_PROMPT

client = Anthropic()

class ResearchAgent:
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.messages = []
        self.tool_calls_count = 0
    
    def log(self, msg: str) -> None:
        if self.verbose:
            print(f"\n{'='*50}\n{msg}\n{'='*50}")
    
    def execute_tool(self, tool_name: str, tool_input: dict) -> str:
        """Выполняет инструмент и возвращает результат."""
        self.tool_calls_count += 1
        self.log(f"Инструмент #{self.tool_calls_count}: {tool_name}\nВвод: {tool_input}")
        
        tool_fn = TOOL_FUNCTIONS.get(tool_name)
        if not tool_fn:
            return f"Инструмент '{tool_name}' не найден"
        
        try:
            result = tool_fn(**tool_input)
            result_str = str(result)
            self.log(f"Результат: {result_str[:500]}...")
            return result_str
        except Exception as e:
            return f"Ошибка: {e}"
    
    def run(self, task: str, max_steps: int = 15) -> str:
        """Запускает агента для выполнения задачи."""
        
        self.log(f"Задача: {task}")
        self.messages = [{"role": "user", "content": task}]
        
        for step in range(max_steps):
            response = client.messages.create(
                model="claude-opus-4-8",
                max_tokens=2048,
                system=SYSTEM_PROMPT,
                tools=TOOL_SCHEMAS,
                messages=self.messages
            )
            
            # Агент завершил
            if response.stop_reason == "end_turn":
                final_text = ""
                for block in response.content:
                    if hasattr(block, "text"):
                        final_text += block.text
                self.log(f"Агент завершил за {step+1} шагов, {self.tool_calls_count} вызовов инструментов")
                return final_text
            
            # Агент вызывает инструменты
            if response.stop_reason == "tool_use":
                self.messages.append({"role": "assistant", "content": response.content})
                
                tool_results = []
                for block in response.content:
                    if block.type == "text" and block.text:
                        self.log(f"Мысль агента: {block.text}")
                    
                    if block.type == "tool_use":
                        result = self.execute_tool(block.name, block.input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result
                        })
                
                self.messages.append({"role": "user", "content": tool_results})
        
        return "Превышен лимит шагов. Результат неполный."
```

---

## 8.6 Шаг 4: Точка входа (`main.py`)

```python
# exercises/08_research_agent/main.py
from agent import ResearchAgent

def main():
    agent = ResearchAgent(verbose=True)
    
    print("Research Assistant")
    print("=" * 50)
    topic = input("Введи тему для исследования: ").strip()
    
    if not topic:
        topic = "Применение LLM в медицине"
    
    task = f"""Проведи исследование на тему: "{topic}"

Твои шаги:
1. Составь план исследования (3-5 подвопросов)
2. Найди информацию по каждому подвопросу
3. Сохрани ключевые факты
4. Напиши финальный отчёт

Начни с плана."""

    report = agent.run(task)
    
    print("\n" + "="*50)
    print("ФИНАЛЬНЫЙ ОТЧЁТ")
    print("="*50)
    print(report)
    
    # Сохраняем отчёт
    filename = f"report_{topic[:30].replace(' ', '_')}.md"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"# Отчёт по теме: {topic}\n\n{report}")
    print(f"\nОтчёт сохранён в {filename}")

if __name__ == "__main__":
    main()
```

---

## 8.7 Запуск и тестирование

```bash
# Установка зависимостей
pip install anthropic

# Установи API ключ
export ANTHROPIC_API_KEY="твой_ключ"

# Запуск
cd exercises/08_research_agent
python main.py
```

**Темы для тестирования:**
- "Использование ИИ в образовании"
- "Сравнение архитектур трансформеров"
- "Тренды в разработке мобильных приложений 2025"

---

## 8.8 Что можно улучшить (идеи для практики)

| Улучшение | Описание |
|-----------|----------|
| **Реальный поиск** | Подключить SerpApi, DuckDuckGo API, Tavily |
| **Векторная память** | Сохранять факты в ChromaDB для семантического поиска |
| **Streaming** | Показывать ответ агента по мере генерации |
| **Кэширование** | Не повторять одинаковые поисковые запросы |
| **Экспорт** | Генерировать PDF или HTML-отчёты |
| **Multi-agent** | Отдельный агент-критик для проверки отчёта |

---

## 8.9 Что ты теперь знаешь

Поздравляю! Ты прошёл курс и теперь понимаешь:

| Концепция | Где использовалась в проекте |
|-----------|------------------------------|
| **LLM vs Agent** | Агент итеративно вызывает инструменты |
| **Планирование** | Агент составляет план исследования |
| **Память** | save_note + история сообщений |
| **Tool Use** | web_search, read_webpage, save_note |
| **ReAct** | Мысль → Действие → Наблюдение → Мысль |
| **Многошаговость** | Несколько циклов до финального отчёта |
| **Single Agent** | Один агент с несколькими инструментами |

---

## Финальный проект (на твой выбор)

Выбери одно из трёх:

### Вариант A: Персональный ассистент
Агент, который помнит твои предпочтения, помогает с задачами и может напоминать о важных делах.

### Вариант B: Агент-аналитик данных
Агент, который принимает CSV-файл, анализирует данные, строит текстовые графики и пишет отчёт.

### Вариант C: Мультиагентный дебатёр
Два агента обсуждают заданную тему (один "за", один "против"), третий выносит вердикт.

---

**Ты прошёл курс! Теперь строй что-нибудь настоящее.**
