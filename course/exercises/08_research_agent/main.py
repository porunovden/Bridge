"""Точка входа для агента-исследователя."""
from agent import ResearchAgent


def main():
    agent = ResearchAgent(verbose=True)

    print("=== Research Assistant ===")
    topic = input("Тема для исследования: ").strip()

    if not topic:
        topic = "Применение ИИ-агентов в бизнесе 2025"

    task = f"""Проведи исследование на тему: "{topic}"

Шаги:
1. Составь план (3-5 подвопросов)
2. Найди информацию по каждому подвопросу
3. Сохрани ключевые факты через save_note
4. Напиши финальный отчёт"""

    report = agent.run(task)

    print("\n" + "="*60)
    print("ФИНАЛЬНЫЙ ОТЧЁТ")
    print("="*60)
    print(report)

    filename = f"report_{topic[:30].replace(' ', '_')}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# Отчёт: {topic}\n\n{report}")
    print(f"\nОтчёт сохранён: {filename}")


if __name__ == "__main__":
    main()
