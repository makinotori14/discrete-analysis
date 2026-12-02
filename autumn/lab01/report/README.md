# Отчёт к лабораторной работе № 7

- `report.tex` — исходник по структуре `info/report_template.tex`, с оформлением как у отчёта к лабораторной № 8.
- `report.pdf` — собранный отчёт.
- `benchmark.py` — сравнение производительности текущего `../main.cpp` с вариантом без монотонного стека.
- `results.json` — исходные результаты замеров, использованные в отчёте.

Сборка из этой директории (XeLaTeX; шрифты Times New Roman, Arial и Courier New):

```sh
mkdir -p /tmp/lab01-report-build
xelatex -interaction=nonstopmode -halt-on-error -output-directory=/tmp/lab01-report-build report.tex
cp /tmp/lab01-report-build/report.pdf report.pdf
```

Повторение замеров:

```sh
python3 benchmark.py
```

Скрипт компилирует обе программы во временной директории и обновляет `results.json`. Таблица в `report.tex` содержит результаты исходного запуска; после повторных замеров её нужно обновить вручную, если они должны войти в PDF.
