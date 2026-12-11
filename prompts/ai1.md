# AI 1 — Claude

| | |
|---|---|
| Туслах | Claude Code (Anthropic) |
| Загвар | Claude Opus 5.5 (`claude-opus-5-5`) |
| Огноо | 2026-12-09 |
| Тестийн файл | [`tests_ai1/test_calc_ai1.py`](../tests_ai1/test_calc_ai1.py) (давталт 1), [`tests_ai1/test_calc_ai1_iter2.py`](../tests_ai1/test_calc_ai1_iter2.py) (давталт 2) |
| Засваргүй эх хувилбар | [`ai1-original-test_calc.py`](ai1-original-test_calc.py) |

## Prompt 1 (2026-12-09)

`calc.py`-гийн бүтэн кодтой (docstring-спецификацитай нь) хамт:

```
Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд,
parametrize ашигла. Спецификаци нь docstring-д бий.
```

Засваргүй эх хувилбарыг ажиллуулсан: `3 failed, 46 passed` ([`results/ai1-raw.txt`](../results/ai1-raw.txt)).

## Prompt 2 — хэмжүүрээр давталт (2026-12-09)

Засварын дараа `pytest --cov-report=term-missing`-ийн Missing багана хоосон (Line 100%, Branch 100%)
байсан тул coverage-д харагддаггүй дутагдлыг хэлсэн:

```
Coverage 100% боловч дараах зааг утгуудын ХҮЧИНТЭЙ тал тестлэгдээгүй байна:
att=10, lab=40, quiz=10, exam=30 (зөвшөөрөгдөх дээд зааг), quiz2<0,
мөн спецификацийн 'буцаах утга ҮРГЭЛЖ 0-100' заалт. Нэмэлт тест бич.
```
