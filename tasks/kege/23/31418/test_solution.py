import pytest
from solution import solve

def test_main_answer():
    """
    Проверка эталонного ответа с сайта Компегэ.
    """
    expected = "1463846"
    # TODO: Передай в solve() необходимые аргументы (путь к файлу или стартовые значения)
    result = str(solve())
    assert result == expected, f"Ожидалось {expected}, но получено {result}"

# TODO (для ИИ-Агента): 
# Проанализируй README.md и найди демонстрационный пример траектории/вычислений.
# Напиши функцию test_example(), которая проверяет solve() на данных из примера.
