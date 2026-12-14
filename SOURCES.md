# Источники

- ChatGPT (OpenAI), `src/hw2/__init__.py`. Импорты для CLI и функция `main()` с разбором аргументов через `argparse`. Функция обрабатывает команды `build`, `decode` и ключ `--variant`. Для `build` она выбирает источник порождающей матрицы и вызывает `run_build`. Для `decode` она передаёт `--code` и `--received` в существующую функцию `run_decode`. Диагностика и время работы выводятся в `stderr`.
- ChatGPT (OpenAI), `src/hw2/formats.py`. Импорты и функции `parse_binary_vector`, `_parse_generator_rows`, обновлённая `read_generator_matrix` и `read_code_description`. Общие функции разбирают битовые строки и проверяют систематическую форму порождающей матрицы. Чтение JSON восстанавливает матрицы и таблицу синдромов, проверяет их размеры и согласованность.
