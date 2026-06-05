# Модуль 03: Память агента

## Цель модуля

Понять, как агенты хранят и извлекают информацию — от контекстного окна до векторных баз данных.

---

## 3.1 Проблема памяти у LLM

У обычной LLM нет памяти. Каждый запрос — чистый лист. Если начать новый разговор, модель не помнит, что вы обсуждали вчера.

**Следствия:**
- Нельзя сослаться на предыдущий разговор
- Нельзя накапливать знания о пользователе
- При длинных задачах теряется контекст (контекстное окно ограничено)

---

## 3.2 Четыре типа памяти

```
┌─────────────────────────────────────────────────────────────┐
│                     ТИПЫ ПАМЯТИ                             │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  In-context  │  │  External    │  │    Parametric    │  │
│  │  (короткая)  │  │  (внешняя)   │  │    (в весах)     │  │
│  │              │  │              │  │                  │  │
│  │ Текущий      │  │ Файлы, БД,   │  │ Знания из        │  │
│  │ промпт +     │  │ векторные    │  │ обучения         │  │
│  │ история чата │  │ хранилища    │  │                  │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐    │
│  │              Episodic (эпизодическая)               │    │
│  │   История прошлых действий и их результатов         │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

---

## 3.3 In-context память (кратковременная)

Это всё, что находится в текущем контекстном окне: промпт, история диалога, промежуточные результаты.

**Ограничения:**
- Лимит токенов (например, 200K у Claude)
- Теряется при новом разговоре
- Дорогая — каждый токен стоит денег

**Когда использовать:** Текущая сессия, короткие задачи.

```python
# Простая реализация in-context памяти
conversation_history = []

def chat(user_message: str) -> str:
    conversation_history.append({
        "role": "user",
        "content": user_message
    })
    
    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=1024,
        messages=conversation_history  # Вся история в каждом запросе
    )
    
    assistant_message = response.content[0].text
    conversation_history.append({
        "role": "assistant",
        "content": assistant_message
    })
    
    return assistant_message
```

---

## 3.4 External память (долгосрочная)

Внешнее хранилище, к которому агент обращается по мере необходимости. Не ограничена размером.

**Типы:**
- **Файловая система** — простые текстовые файлы
- **Реляционные БД** — структурированные данные (SQLite, PostgreSQL)
- **Векторные БД** — семантический поиск (Chroma, Pinecone, Qdrant)
- **Key-value хранилища** — быстрый доступ по ключу (Redis)

---

## 3.5 Семантическая память и RAG

**RAG (Retrieval-Augmented Generation)** — агент ищет релевантные фрагменты в базе знаний и добавляет их в контекст.

```
Вопрос пользователя
        ↓
[Создать embedding вопроса]
        ↓
[Найти похожие документы в векторной БД]
        ↓
[Добавить найденные документы в промпт]
        ↓
[LLM генерирует ответ с учётом документов]
        ↓
Ответ
```

**Как работают embeddings:**

Embeddings превращают текст в числовой вектор. Похожие по смыслу тексты имеют похожие векторы.

```
"Кошка сидит на диване"    → [0.2, 0.8, 0.1, ...]
"Котёнок лежит на диване"  → [0.21, 0.79, 0.11, ...]  ← близко
"Курс доллара вырос"       → [0.9, 0.1, 0.7, ...]     ← далеко
```

---

## 3.6 Эпизодическая память

Агент запоминает, что делал, и использует это для улучшения работы.

```python
# Пример структуры эпизодической памяти
episode = {
    "task": "Найти статью о GPT-4",
    "steps": [
        {"action": "web_search", "query": "GPT-4 paper", "result": "..."},
        {"action": "read_url", "url": "arxiv.org/...", "result": "..."},
    ],
    "outcome": "success",
    "duration_seconds": 12,
    "lesson": "Arxiv даёт лучшие результаты для научных статей"
}
```

Со временем агент учится: **"В прошлый раз я искал так — получилось, буду делать то же самое"**.

---

## 3.7 Управление контекстом: что делать, когда он переполняется

При длинных задачах контекст заканчивается. Стратегии:

### Summarization (сжатие)
```python
def compress_history(history: list) -> list:
    """Сжимает старую историю в резюме."""
    if len(history) > 20:  # Если больше 20 сообщений
        old_messages = history[:-10]  # Берём всё кроме последних 10
        
        summary = client.messages.create(
            model="claude-haiku-4-5-20251001",  # Дешёвая модель для резюме
            max_tokens=512,
            messages=[{
                "role": "user",
                "content": f"Кратко резюмируй этот разговор:\n{old_messages}"
            }]
        ).content[0].text
        
        # Заменяем старые сообщения на резюме
        return [{"role": "system", "content": f"Резюме предыдущего разговора: {summary}"}] + history[-10:]
    
    return history
```

### Sliding window (скользящее окно)
Оставляем только последние N сообщений.

### Selective retention (избирательное хранение)
Сохраняем только важные сообщения (отмечаем их флагом).

---

## 3.8 Практический пример: агент с памятью

```python
import json
from pathlib import Path
from anthropic import Anthropic

client = Anthropic()

class AgentMemory:
    def __init__(self, memory_file: str = "memory.json"):
        self.memory_file = Path(memory_file)
        self.data = self._load()
    
    def _load(self) -> dict:
        if self.memory_file.exists():
            return json.loads(self.memory_file.read_text())
        return {"facts": [], "conversations": []}
    
    def save(self) -> None:
        self.memory_file.write_text(json.dumps(self.data, ensure_ascii=False, indent=2))
    
    def remember_fact(self, fact: str) -> None:
        self.data["facts"].append(fact)
        self.save()
    
    def get_context(self) -> str:
        """Формирует контекст из сохранённых фактов."""
        if not self.data["facts"]:
            return ""
        facts_text = "\n".join(f"- {f}" for f in self.data["facts"][-10:])  # Последние 10
        return f"Что я знаю о пользователе:\n{facts_text}"


memory = AgentMemory()

def agent_chat(user_input: str) -> str:
    context = memory.get_context()
    
    system_prompt = """Ты помощник с памятью. 
Если пользователь сообщает факт о себе — запомни его (начни сообщение с [ЗАПОМНИ: ...]).
Используй известные факты в разговоре."""
    
    if context:
        system_prompt += f"\n\n{context}"
    
    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=512,
        system=system_prompt,
        messages=[{"role": "user", "content": user_input}]
    )
    
    answer = response.content[0].text
    
    # Извлекаем и сохраняем новые факты
    if "[ЗАПОМНИ:" in answer:
        start = answer.index("[ЗАПОМНИ:") + 9
        end = answer.index("]", start)
        fact = answer[start:end].strip()
        memory.remember_fact(fact)
        answer = answer.replace(f"[ЗАПОМНИ: {fact}]", "").strip()
    
    return answer
```

**Смотри:** `exercises/03_memory_agent.py`

---

## Вопросы для самопроверки

1. Перечисли четыре типа памяти. В чём принципиальное отличие in-context от external?
2. Что такое RAG и зачем он нужен?
3. Объясни принцип embeddings. Почему похожие тексты имеют близкие векторы?
4. Когда агенту нужно сжимать контекст и какие есть стратегии?
5. Что такое эпизодическая память и как она улучшает работу агента?

---

## Практическое задание

Реши задачу: агент помогает вести список дел (to-do list). Он должен:
- Помнить список между сессиями (сохранять в файл)
- При добавлении задачи — сохранять дату и приоритет
- При запросе — показывать актуальный список
- Отмечать выполненные задачи

Набросай структуру данных для хранения и напиши, как агент будет читать/писать эту память.

Запиши в `exercises/03_todo_memory.md`

---

**Следующий модуль:** [Использование инструментов](module_04_tools.md)
