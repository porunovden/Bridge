# Модуль 06: Многошаговые задачи и оркестрация

## Цель модуля

Понять, как агенты выполняют длинные задачи, управляют состоянием и взаимодействуют друг с другом.

---

## 6.1 Что такое многошаговая задача?

Многошаговая задача — это задача, которую нельзя решить за одно действие. Она требует:
- Цепочки зависимых шагов
- Хранения промежуточных результатов
- Адаптации плана по мере выполнения

**Примеры:**
- Провести исследование → проанализировать → написать отчёт → отправить
- Найти баг → воспроизвести → исправить → написать тест → задеплоить
- Собрать данные из API → очистить → загрузить в БД → построить дашборд

---

## 6.2 Управление состоянием (State Management)

При длинных задачах агенту нужно хранить состояние — что уже сделано.

```python
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

class StepStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    FAILED = "failed"

@dataclass
class Step:
    id: str
    description: str
    status: StepStatus = StepStatus.PENDING
    result: Any = None
    error: str = None

@dataclass
class AgentState:
    task: str
    steps: list[Step] = field(default_factory=list)
    context: dict = field(default_factory=dict)  # Промежуточные данные
    
    def add_step(self, step_id: str, description: str) -> Step:
        step = Step(id=step_id, description=description)
        self.steps.append(step)
        return step
    
    def complete_step(self, step_id: str, result: Any) -> None:
        step = next(s for s in self.steps if s.id == step_id)
        step.status = StepStatus.DONE
        step.result = result
        self.context[step_id] = result  # Сохраняем результат для следующих шагов
    
    def get_progress(self) -> str:
        total = len(self.steps)
        done = sum(1 for s in self.steps if s.status == StepStatus.DONE)
        return f"{done}/{total} шагов выполнено"
```

---

## 6.3 Оркестрация: кто управляет агентом?

**Оркестратор** — это компонент, который координирует выполнение задачи.

```
┌─────────────────────────────────────────────────────────┐
│                   ОРКЕСТРАТОР                           │
│                                                         │
│  Получить задачу → Создать план → Выполнять шаги →      │
│  Проверить результат → Следующий шаг или завершить      │
└─────────────────────────────────────────────────────────┘
         ↓                    ↓                   ↓
    Инструменты           Подагенты           Пользователь
```

### Оркестратор как LLM:
Сам агент (LLM) решает что делать дальше. Гибко, но дорого.

### Оркестратор как код:
Программный код управляет порядком шагов. Предсказуемо, эффективно.

```python
class Orchestrator:
    def __init__(self, agent):
        self.agent = agent
        self.state = None
    
    def run(self, task: str) -> str:
        self.state = AgentState(task=task)
        
        # Фаза 1: планирование
        plan = self.agent.create_plan(task)
        for step in plan:
            self.state.add_step(step["id"], step["description"])
        
        # Фаза 2: выполнение
        for step in self.state.steps:
            print(f"Выполняю: {step.description}")
            
            try:
                # Передаём контекст из предыдущих шагов
                result = self.agent.execute_step(
                    step=step,
                    context=self.state.context
                )
                self.state.complete_step(step.id, result)
                
            except Exception as e:
                step.status = StepStatus.FAILED
                step.error = str(e)
                
                # Решаем: повторить, пропустить или остановиться
                if not self.handle_failure(step):
                    break
        
        return self.agent.summarize(self.state)
```

---

## 6.4 Checkpoint и восстановление

Длинные задачи могут прерываться. Сохраняй контрольные точки:

```python
import json
from pathlib import Path

class CheckpointManager:
    def __init__(self, task_id: str):
        self.path = Path(f"checkpoints/{task_id}.json")
        self.path.parent.mkdir(exist_ok=True)
    
    def save(self, state: AgentState) -> None:
        data = {
            "task": state.task,
            "steps": [
                {
                    "id": s.id,
                    "description": s.description,
                    "status": s.status.value,
                    "result": s.result
                }
                for s in state.steps
            ],
            "context": state.context
        }
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2))
        print(f"Checkpoint сохранён: {self.path}")
    
    def load(self) -> AgentState | None:
        if not self.path.exists():
            return None
        
        data = json.loads(self.path.read_text())
        state = AgentState(task=data["task"])
        
        for step_data in data["steps"]:
            step = state.add_step(step_data["id"], step_data["description"])
            step.status = StepStatus(step_data["status"])
            step.result = step_data["result"]
        
        state.context = data["context"]
        print(f"Восстановлено из checkpoint: {self.path}")
        return state
```

---

## 6.5 Параллельное выполнение

Независимые шаги можно выполнять параллельно:

```python
import asyncio

async def execute_parallel_steps(steps: list, agent) -> list:
    """Выполняет независимые шаги параллельно."""
    
    async def run_step(step):
        return await agent.async_execute(step)
    
    # Запускаем все шаги одновременно
    results = await asyncio.gather(
        *[run_step(step) for step in steps],
        return_exceptions=True  # Не прерываемся при ошибке одного
    )
    
    return results

# Пример: параллельный сбор данных
async def research_multiple_topics(topics: list[str]) -> dict:
    tasks = [fetch_info(topic) for topic in topics]
    results = await asyncio.gather(*tasks)
    return dict(zip(topics, results))
```

```
До (последовательно):   [Тема1] → [Тема2] → [Тема3] = 9 сек
После (параллельно):    [Тема1]
                        [Тема2]  → все вместе = 3 сек
                        [Тема3]
```

---

## 6.6 Human-in-the-loop (человек в цикле)

Для важных или рискованных действий агент должен спрашивать разрешение.

```python
from enum import Enum

class ApprovalLevel(Enum):
    AUTO = "auto"          # Выполнять автоматически
    ASK = "ask"            # Спрашивать пользователя
    BLOCK = "block"        # Запрещено

# Политика подтверждений
APPROVAL_POLICY = {
    "web_search": ApprovalLevel.AUTO,
    "read_file": ApprovalLevel.AUTO,
    "write_file": ApprovalLevel.ASK,
    "delete_file": ApprovalLevel.BLOCK,
    "send_email": ApprovalLevel.ASK,
    "deploy": ApprovalLevel.ASK,
}

def request_tool(tool_name: str, tool_input: dict) -> dict:
    level = APPROVAL_POLICY.get(tool_name, ApprovalLevel.ASK)
    
    if level == ApprovalLevel.BLOCK:
        return {"error": f"Инструмент {tool_name} запрещён политикой"}
    
    if level == ApprovalLevel.ASK:
        print(f"\nАгент хочет выполнить: {tool_name}")
        print(f"Параметры: {tool_input}")
        answer = input("Разрешить? [y/n/edit]: ").strip().lower()
        
        if answer == 'n':
            return {"error": "Отменено пользователем"}
        if answer == 'edit':
            # Позволяем изменить параметры
            new_input = input("Введите изменённые параметры (JSON): ")
            import json
            tool_input = json.loads(new_input)
    
    return execute_tool(tool_name, tool_input)
```

---

## 6.7 Мониторинг и логирование

При длинных задачах важно знать, что происходит:

```python
import time
from datetime import datetime

class AgentLogger:
    def __init__(self, task_id: str):
        self.task_id = task_id
        self.start_time = time.time()
        self.events = []
    
    def log(self, event_type: str, data: dict) -> None:
        event = {
            "timestamp": datetime.now().isoformat(),
            "elapsed": round(time.time() - self.start_time, 2),
            "type": event_type,
            **data
        }
        self.events.append(event)
        print(f"[{event['elapsed']}s] {event_type}: {data}")
    
    def log_tool_call(self, tool: str, input: dict, result: dict) -> None:
        self.log("tool_call", {"tool": tool, "input": input, "result": result})
    
    def log_thought(self, thought: str) -> None:
        self.log("thought", {"content": thought})
    
    def summary(self) -> str:
        total_calls = sum(1 for e in self.events if e["type"] == "tool_call")
        return f"Задача {self.task_id}: {total_calls} вызовов инструментов за {round(time.time() - self.start_time, 1)}с"
```

---

## Вопросы для самопроверки

1. Что такое состояние агента и почему его нужно явно хранить?
2. Зачем нужны checkpoint-ы? Когда они особенно важны?
3. Какие шаги можно выполнять параллельно, а какие — нет?
4. Что такое human-in-the-loop и для каких задач это необходимо?
5. Чем оркестратор-LLM отличается от оркестратора-кода? Когда что лучше?

---

## Практическое задание

Спроектируй агента для следующей задачи:

**"Каждый день в 9:00 агент должен:**
1. Проверить список задач из файла `tasks.txt`
2. Для каждой задачи найти связанную информацию в интернете
3. Подготовить краткое резюме
4. Сохранить результат в `reports/YYYY-MM-DD.md`"

Нарисуй схему (текстом): какие компоненты нужны, как они взаимодействуют, где хранится состояние, что делать при ошибке на шаге 2.

Запиши в `exercises/06_daily_agent_design.md`

---

**Следующий модуль:** [Архитектуры агентов](module_07_architectures.md)
