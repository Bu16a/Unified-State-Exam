import glob
import os
import re
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Загружаем переменные из .env файла
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError(
        "[!] GEMINI_API_KEY не найден в файле .env. Проверь настройки!"
    )

# 2. Инициализируем клиент Gemini
client = genai.Client(api_key=api_key)


def generate_code_for_task(readme_text: str) -> str:
    """Отправляет условие задачи в Gemini и получает решения и тесты."""
    prompt = f"""
        Ты — опытный преподаватель по информатике и разработчик на Python.
        Проанализируй условие задачи ЕГЭ по информатике:

        ---
        {readme_text}
        ---

        Твоя задача:
        1. Написать корректное решение в файле solution.py с основной функцией `solve()`.
        2. Написать юнит-тесты на `pytest` в файле test_solution.py.
        - В тестах импортируй `solve` из `solution`.
        - Если в условии есть демонстрационный пример (траектории, небольшие входные данные), НАПИШИ ПОД НЕГО ОТДЕЛЬНЫЙ ТЕСТ `test_example()`.
        - Добавь `test_main_answer()` для проверки конечного ответа (если ответ очевиден или приведен в файле).

        Ответь СТРОГО в следующем формате (без лишних приветствий и вводного текста):

        ```python
        # solution.py
        <код файла solution.py>
        ```

        ```python
        # test_solution.py
        <код файла test_solution.py>
        ```
        """
    response = client.models.generate_content(
        model="gemini-3.5-flash", 
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.1,  # Низкая температура для стабильности кода
        ),
    )
    return response.text


def extract_code_blocks(llm_output: str) -> tuple[str | None, str | None]:
    # Ищем блоки кода внутри ```python ... ```
    pattern = r"```python\n(.*?)```"
    blocks = re.findall(pattern, llm_output, re.DOTALL)
    if len(blocks) >= 2:
        return blocks[0].strip(), blocks[1].strip()
    return None, None

def process_tasks(base_dir: str):
    """Обходит все папки с задачами и заполняет их кодом."""
    readme_files = glob.glob(os.path.join(base_dir, "*", "README.md"))
    if not readme_files:
        print(f"[!] В директории {base_dir} не найдено задач (README.md).")
        return

    print(f"[*] Найдено задач для обработки: {len(readme_files)}\n")

    for readme_path in readme_files:
        task_dir = os.path.dirname(readme_path)
        task_name = os.path.basename(task_dir)
        solution_path = os.path.join(task_dir, "solution.py")
        test_path = os.path.join(task_dir, "test_solution.py")

        print(f"--> Обработка задачи [{task_name}]...")

        with open(readme_path, "r", encoding="utf-8") as f:
            readme_text = f.read()

        try:
            llm_output = generate_code_for_task(readme_text)
            solution_code, test_code = extract_code_blocks(llm_output)

            if solution_code and test_code:
                with open(solution_path, "w", encoding="utf-8") as f:
                    f.write(solution_code + "\n")
                with open(test_path, "w", encoding="utf-8") as f:
                    f.write(test_code + "\n")

                print(f"    [+] Успешно сгенерированы solution.py и test_solution.py")
            else:
                print(f"    [-] Не удалось распарсить блоки кода из ответа ИИ.")

        except Exception as e:
            print(f"    [!] Ошибка при вызове Gemini API: {e}")

if __name__ == "__main__":
    # Указываем путь к нужной папке (например, к заданию 23)
    target_directory = os.path.join("tasks", "kege", "23")
    process_tasks(target_directory)