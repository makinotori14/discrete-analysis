# Отчёт к лабораторной работе № 9

- `report.tex` — исходник в том же формате, что у предыдущих лабораторных, по структуре `info/report_template.tex`.
- `report.pdf` — собранный отчёт.
- `check_and_benchmark.py` — проверка алгоритмом Флойда — Уоршелла и сравнение с Дейкстрой с линейным поиском минимума.
- `results.json` — фактические результаты проверки и замеров, использованные в отчёте.

Постановка и формат ввода описаны по `../main.cpp`: отдельного файла условия в папке нет. Номер варианта и числовые ограничения не добавлялись.

Сборка из этой директории (XeLaTeX; шрифты Times New Roman, Arial и Courier New):

```sh
build_dir=$(mktemp -d)
xelatex -interaction=nonstopmode -halt-on-error -output-directory="$build_dir" report.tex
xelatex -interaction=nonstopmode -halt-on-error -output-directory="$build_dir" report.tex
cp "$build_dir/report.pdf" report.pdf
```

Повторение проверок и замеров:

```sh
python3 check_and_benchmark.py
```

Скрипт компилирует текущий `../main.cpp` и сравнительную программу во временной директории и обновляет `results.json`. Обе программы проверяются на 8 специальных и 250 случайных графах, а на больших наборах их ответы сравниваются между собой. Таблица в `report.tex` содержит результаты исходного запуска; после повторных замеров её нужно обновить вручную, если они должны войти в PDF.
