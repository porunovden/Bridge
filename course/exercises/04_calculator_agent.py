"""
Задание 04: Агент-калькулятор

Реализуй агента с двумя инструментами:
1. calculate(expression) — вычисляет выражение
2. explain_step(step) — объясняет шаг

Тест:
- "Сколько будет 15% от 8500?"
- "Если я трачу 3500 в день, сколько за год?"
"""
from anthropic import Anthropic

client = Anthropic()

# --- Инструменты ---

def calculate(expression: str) -> dict:
    """TODO: вычисли выражение и верни {"result": ..., "expression": ...}"""
    raise NotImplementedError


def explain_step(step: str) -> dict:
    """TODO: просто верни {"explanation": f"Шаг: {step}"}"""
    raise NotImplementedError


TOOLS = {
    "calculate": calculate,
    "explain_step": explain_step,
}

# TODO: заполни схемы инструментов для Claude API
TOOL_SCHEMAS = [
    # {
    #     "name": "calculate",
    #     "description": "...",
    #     "input_schema": {...}
    # },
    # ...
]


# --- Агент ---

def run_calculator_agent(question: str) -> str:
    """
    TODO: реализуй агента, который:
    1. Получает вопрос
    2. Использует calculate и explain_step
    3. Показывает ход решения
    4. Возвращает финальный ответ
    """
    raise NotImplementedError


def main():
    questions = [
        "Сколько будет 15% от 8500?",
        "Если я трачу 3500 в день, сколько за год?",
        "Площадь комнаты 4.5 на 6.2 метра. Сколько нужно плитки, если одна плитка 30x30 см?",
    ]

    for question in questions:
        print(f"\nВопрос: {question}")
        print("-" * 40)
        answer = run_calculator_agent(question)
        print(f"Ответ: {answer}")


if __name__ == "__main__":
    main()
