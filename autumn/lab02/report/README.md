# Отчёт к лабораторной работе № 8

- `report.tex` — исходник по структуре `info/report_template.tex`.
- `report.pdf` — собранный отчёт.
- `check_and_benchmark.py` — локальная проверка полным перебором и сравнение производительности с повторным полным просмотром отрезков.
- `results.json` — фактические результаты проверки и замеров, использованные в отчёте.

Сборка из этой директории (XeLaTeX; шрифты Times New Roman, Arial и Courier New):

```sh
xelatex -interaction=nonstopmode -halt-on-error -output-directory=/tmp report.tex
cp /tmp/report.pdf report.pdf
```

Повторение проверок и замеров:

```sh
python3 check_and_benchmark.py
```

Скрипт компилирует текущий `../main.cpp` и эталонную программу во временной директории и обновляет `results.json`. Таблица в `report.tex` содержит результаты исходного запуска; после повторных замеров её нужно обновить вручную, если они должны войти в PDF.
