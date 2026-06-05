"""Главный класс агента-исследователя."""
from anthropic import Anthropic
from tools import TOOL_SCHEMAS, TOOL_FUNCTIONS
from prompts import SYSTEM_PROMPT

client = Anthropic()


class ResearchAgent:
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.messages = []
        self.step_count = 0

    def _log(self, label: str, text: str) -> None:
        if self.verbose:
            print(f"\n[{label}]\n{text}\n{'-'*40}")

    def _execute_tool(self, name: str, input_data: dict) -> str:
        self.step_count += 1
        self._log(f"Инструмент #{self.step_count}: {name}", str(input_data))

        fn = TOOL_FUNCTIONS.get(name)
        if not fn:
            return f"Неизвестный инструмент: {name}"

        try:
            result = fn(**input_data)
            result_str = str(result)
            self._log("Результат", result_str[:300])
            return result_str
        except Exception as e:
            return f"Ошибка: {e}"

    def run(self, task: str, max_steps: int = 15) -> str:
        self._log("Задача", task)
        self.messages = [{"role": "user", "content": task}]
        self.step_count = 0

        for _ in range(max_steps):
            response = client.messages.create(
                model="claude-opus-4-8",
                max_tokens=2048,
                system=SYSTEM_PROMPT,
                tools=TOOL_SCHEMAS,
                messages=self.messages
            )

            if response.stop_reason == "end_turn":
                final = "".join(
                    b.text for b in response.content if hasattr(b, "text")
                )
                self._log("Завершено", f"{self.step_count} вызовов инструментов")
                return final

            if response.stop_reason == "tool_use":
                self.messages.append({"role": "assistant", "content": response.content})

                results = []
                for block in response.content:
                    if block.type == "text" and block.text:
                        self._log("Мысль", block.text)
                    if block.type == "tool_use":
                        result = self._execute_tool(block.name, block.input)
                        results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result
                        })

                self.messages.append({"role": "user", "content": results})

        return "Превышен лимит шагов."
