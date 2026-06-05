"""
Задание 02: Планирование

Реализуй функцию create_plan(), которая принимает задачу
и возвращает список конкретных шагов.

Запусти и проверь на задаче: "Провести исследование рынка для нового мобильного приложения"
"""
from anthropic import Anthropic

client = Anthropic()


def create_plan(task: str) -> list[str]:
    """
    TODO: реализуй эту функцию.

    Подсказка: отправь запрос к Claude с инструкцией
    разбить задачу на конкретные шаги.
    Парсь ответ — извлеки нумерованный список.
    """
    raise NotImplementedError("Реализуй эту функцию")


def main():
    task = "Провести исследование рынка для нового мобильного приложения"

    print(f"Задача: {task}\n")
    print("Создаю план...")

    steps = create_plan(task)

    print(f"\nПлан из {len(steps)} шагов:")
    for i, step in enumerate(steps, 1):
        print(f"  {i}. {step}")


if __name__ == "__main__":
    main()
