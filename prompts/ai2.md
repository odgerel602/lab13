# AI 2 — Claude Haiku 5.5 (claude-haiku-5-5)

- **Хэрэгсэл:** Claude Code (VS Code extension) — шинэ, контекстгүй агент; зөвхөн calc.py-г уншиж, тестийн файл бичих эрхтэй
- **Загвар:** Claude Haiku 5.5 (claude-haiku-5-5)
- **Огноо:** 2026-12-11
- **Гаралт:** `tests_ai2/test_calc.py`

## Prompt 1 — анхны үүсгэлт

> Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Спецификаци нь docstring-д бий.
>
> The module is the file `calc.py` (read it). Write your complete pytest test file to `tests_ai2/test_calc.py` (use `import calc`; the project's pyproject.toml already puts the root on pythonpath). Rules: only read calc.py and write that one test file — do not modify calc.py or any other file, and do not run any commands.

(calc.py-г бүтнээр нь, толгойн спецификацитай нь өгсөн. Нуугдсан алдааны талаар ямар ч сануулга өгөөгүй.)

## Засвар (оюутан, AI-гүйгээр)

Анхны багцын улаан тестүүдийг спецификацитай тулгаж ангилсан — README-ийн «Засварын бүртгэл» хүснэгтийг үз.

## Prompt 2 — хэмжүүрээр давталт (Лекц 13-ын мөчлөг), 2026-12-11

> Iteration 2 (coverage feedback): Таны тестийн pytest-cov --cov-branch term-missing гаралт:
> calc.py  Stmts 39  Miss 0  Branch 30  BrPart 0  Cover 100%  Missing: (хоосон)
> Хамралт 100% ч алдаа нуугдаж болно. Хамралт өгдөггүй газруудад (float заагууд ж: 89.999/90.0, int/float холимог, total_score-ийн бүрэлдэхүүн бүрийн яг заагийн дотор/гадна утгууд, үр дүн 0-100 гэсэн инвариант бүх заагийн хослолд) нэмэлт тест бич.
> Rules: edit only tests_ai2/test_calc.py — APPEND new tests at the end; do not change or remove any existing test or its pytest.mark.xfail marks (those were added after review). Do not modify calc.py, do not run commands.
> (AI 2-т нэмж: "note one expected value in test_gpa_is_average_of_grade_points was corrected from 3.5 to 2.5 because 89.99→B and 79.99→C")
