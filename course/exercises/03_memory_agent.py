"""
Задание 03: Агент с памятью

Реализуй агента, который помнит факты между сообщениями.
Факты сохраняются в memory.json.

Тест:
1. Запусти агента
2. Скажи: "Меня зовут Денис, я люблю Python"
3. Завершись
4. Запусти снова
5. Спроси: "Как меня зовут?"
Агент должен вспомнить!
"""
import json
from pathlib import Path
from anthropic import Anthropic

client = Anthropic()
MEMORY_FILE = Path("memory.json")


def load_memory() -> list[str]:
    """TODO: загрузи список фактов из MEMORY_FILE."""
    raise NotImplementedError


def save_memory(facts: list[str]) -> None:
    """TODO: сохрани список фактов в MEMORY_FILE."""
    raise NotImplementedError


def extract_facts(response_text: str) -> list[str]:
    """
    TODO: извлеки факты из ответа агента.
    Агент помечает факты тегом [ФАКТ: ...]
    Пример: "Понял! [ФАКТ: Пользователя зовут Денис]"
    """
    raise NotImplementedError


def chat_with_memory(user_input: str, facts: list[str]) -> tuple[str, list[str]]:
    """
    TODO: отправь сообщение агенту, передав известные факты в system prompt.
    Верни (ответ_агента, обновлённый_список_фактов).
    """
    raise NotImplementedError


def main():
    facts = load_memory()
    print("Агент с памятью. Введи 'выход' для завершения.")
    print(f"Загружено фактов: {len(facts)}\n")

    while True:
        user_input = input("Ты: ").strip()
        if user_input.lower() in ("выход", "exit", "quit"):
            break

        response, facts = chat_with_memory(user_input, facts)
        save_memory(facts)
        print(f"Агент: {response}\n")


if __name__ == "__main__":
    main()
