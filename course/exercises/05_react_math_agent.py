"""
Задание 05: ReAct-агент для текстовых задач

Реализуй агента с паттерном ReAct, который решает текстовые задачи,
показывая ход рассуждений.

Тест:
"У Маши 5 яблок. Она отдала треть Пете, а остаток поровну разделила
между 4 друзьями. Сколько яблок получил каждый?"
"""
from anthropic import Anthropic

client = Anthropic()

REACT_SYSTEM = """Ты агент, решающий текстовые задачи пошагово.

Формат ответа:
Мысль: [рассуждение]
Действие: calculate
Ввод: {"expression": "..."}

Когда решено:
Финальный ответ: [ответ с объяснением]

Всегда показывай ход решения."""

TOOLS = [
    {
        "name": "calculate",
        "description": "Вычисляет математическое выражение. Используй для каждого шага.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Выражение для вычисления, например '5 / 3' или '5 * 4'"
                }
            },
            "required": ["expression"]
        }
    }
]


def calculate(expression: str) -> dict:
    """TODO: вычисли выражение, верни {"result": ..., "expression": ...}"""
    raise NotImplementedError


def react_agent(problem: str) -> str:
    """
    TODO: реализуй ReAct-агент:
    1. Отправляй задачу в Claude с REACT_SYSTEM
    2. При tool_use — вызывай calculate()
    3. При end_turn — возвращай финальный ответ
    4. Логируй каждый шаг (мысль + действие)
    """
    raise NotImplementedError


def main():
    problems = [
        "У Маши 5 яблок. Она отдала треть Пете, а остаток поровну разделила между 4 друзьями. Сколько яблок получил каждый?",
        "Поезд едет 120 км/ч. Расстояние 450 км. Через сколько часов он прибудет? Сколько минут осталось сверх целых часов?",
    ]

    for problem in problems:
        print(f"\n{'='*60}")
        print(f"Задача: {problem}")
        print('='*60)
        result = react_agent(problem)
        print(f"\nРезультат: {result}")


if __name__ == "__main__":
    main()
