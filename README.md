# Лаборатори №13: Автомат тест үүсгэлт — Pynguin, Hypothesis, LLM

**Оюутан:** А.Төгөлдөр · **Оюутны код:** B242270001 · ШУТИС, Software Engineering
**Хичээл:** F.CSA313 — Программ хангамжийн чанарын баталгаа ба тест (2026)

```
$ python --version
Python 3.12.10
$ pip freeze | grep -iE "pynguin|hypothesis|pytest|mutmut"
hypothesis==6.170.36
mutmut==3.10.0
pynguin==0.48.0
pytest==8.4.2
pytest-cov==7.1.0
```
(эх: [`results/env.txt`](results/env.txt))

Бай модуль: [`calc.py`](calc.py) — лабын турш **өөрчлөөгүй** (`git diff Starter HEAD -- calc.py` хоосон).
Спецификаци (oracle) нь модулийн толгойн docstring-д бий.

Орчин: Windows 11, Git Bash, venv. Windows дээр Pynguin тестийн файлаа бичихдээ кирилл тэмдэгтээс болж
`UnicodeEncodeError: 'charmap'` өгдөг тул `PYTHONUTF8=1` тохируулж ажиллуулсан.

```bash
py -3.12 -m venv venv && source venv/Scripts/activate && pip install -r requirements.txt
mkdir -p results
```

---

## Хэсэг A: Pynguin — хайлтад суурилсан үүсгэлт

```bash
export PYNGUIN_DANGER_AWARE=1 PYTHONUTF8=1
pynguin --project-path . --module-name calc \
        --output-path tests_pynguin --maximum-search-time 60 2>&1 | tee results/pynguin-run.txt
pytest tests_pynguin --cov=calc --cov-branch --cov-report=term-missing \
       --cov-report=json:results/cov-pynguin.json 2>&1 | tee results/pytest-pynguin.txt
python covpct.py results/cov-pynguin.json
```

**Үр дүн:** 25 тест → `23 passed, 2 xfailed` ([`results/pytest-pynguin.txt`](results/pytest-pynguin.txt))

```
results/cov-pynguin.json: Line 38/39 = 97.4%  Branch 29/30 = 96.7%
```

Хамрагдаагүй: `calc.py:51` (`return 100`) — Pynguin `gpa ≥ 3.8` ба `credits ≥ 15` хослолыг 60 секундэд олоогүй.

### Үүссэн тестийн ажиглалт

```python
def test_8():
    var_78 = calc_.scholarship(gpa_val=3.4, credits=254.2, has_violation=())
    assert var_78 == 70

def test_15():
    var_0 = calc_.gpa(scores=b"_")
    assert var_0 == pytest.approx(4.0, abs=0.01, rel=0.01)

def test_2():
    with pytest.raises(ValueError):
        calc_.total_score(att=3.4, lab=60, quiz1=None, quiz2=None, exam=3)
```

- **Regression маягийн assertion:** `test_8`, `test_15` нь функцийг ажиллуулаад гарсан *одоогийн* утгыг
  (`70`, `4.0`) "зөв" гэж хадгалсан. `test_15` нь `bytes` (`b"_"` → бүхэл тоо 95 → "A") дамжуулсан —
  спецификаци огт хамаарахгүй оролтын зан төлөвийг "гэрээ" болгож бэхэлсэн.
- **Хүний тестээс ялгаа:** нэр нь утгагүй (`test_8`, `var_78`), нэг тестэд хамааралгүй функцүүд холилдсон,
  оролт нь бодит бус (`()`, `{}`, `hash`, `lambda`, `object`, кредит `254.2`). Хүн зааг утгыг
  (`lab=40/41`) зориуд сонгодог бол Pynguin салаа хамрахад хангалттай *ямар нэг* утгыг сонгосон
  (`test_2`-т `lab=60` — 41..50 мужаас гадуур).

### Pynguin-ий `xfail(strict=True)`

```python
@pytest.mark.xfail(strict=True)
def test_14():
    var_78 = calc_.scholarship(gpa_val=3.0, credits=False,
                               has_violation={"A": False, "Оноо 0-100 хооронд байх ёстой: ": -4729})
    assert var_78 == 0
    calc_.total_score(att=True, lab=var_78, quiz1=var_78, quiz2=var_78, exam=(False, 1, 409.62))
```

`exam`-д tuple өгсөн тул `exam < 0` харьцуулалт `TypeError` шиддэг. Pynguin `ValueError`-ийг л
"хүлээгдсэн" гэж `pytest.raises` болгодог, өөр exception гарсан дарааллыг "одоо ингэж унадаг" гэж
`xfail(strict=True)`-ээр тэмдэглэдэг. Энэ нь **алдаа олсон гэсэн үг биш** — спецификацид tuple оролтын
тухай заалт байхгүй, зүгээр л буруу төрлийн оролтын одоогийн зан төлөвийг бүртгэсэн.

### Асуулт: Pynguin нуугдсан алдааг олсон уу?

**Үгүй.** 25 тестийн аль нь ч `lab`-ийн 40 < lab ≤ 50 мужийг шалгаагүй (`lab=60`, `1927.65`, `-1345`
гэх мэт хол утгууд л бий), тиймээс алдаатай зан төлөвийг "зөв" гэж assert хийсэн тест энэ удаа үүсээгүй.
Гэхдээ тэр мужид утга өгсөн байсан ч Pynguin `assert total == 41` гэж *одоогийн буруу* үр дүнг
баталгаажуулах байсан — түүнд "буруу" гэж хэлэх oracle байхгүй. Line 97% / Branch 97% гэдэг нь
бараг бүх мөр, салаа *ажилласан* гэсэн үг, *зөв эсэхийг шалгасан* гэсэн үг биш.

---

## Хэсэг B: Hypothesis — шинж чанарт суурилсан тест

Файл: [`tests_hypothesis/test_properties.py`](tests_hypothesis/test_properties.py) — **13 шинж чанар, 6 өөр төрөл**
(+ `gpa([])`-ийн жишээнд суурилсан 1 тест):

| # | Төрөл | Шинж чанар |
|---|---|---|
| 1, 6 | Гаралтын олонлог | `letter_grade ∈ {A,B,C,D,F}`, `scholarship ∈ {0,50,70,100}` |
| 2, 7 | Монотон | `letter_grade`, `scholarship` (gpa, кредит өсөхөд буурахгүй) |
| 3, 8, 9a, 9b | Алдааны гэрээ | `letter_grade` 0-100 гадуур; `scholarship` gpa 0-4 гадуур; `total_score` **талбар бүрд** доод (9a) ба дээд (9b) талд |
| 4, 11 | Муж / инвариант | `0 ≤ gpa ≤ 4`; `0 ≤ total_score ≤ 100` |
| 5, 12 | Метаморф | `gpa(xs+xs) == gpa(xs)`, сэлгэхэд өөрчлөгдөхгүй; `total_score(att+1, …) == total + 1` |
| 6, 10 | Загвар / oracle | `scholarship` == спецээс бичсэн загвар; хүчинтэй оролтод `total_score == нийлбэр` |

**Өргөн мужаар үүсгэх:** #9 нь `@pytest.mark.parametrize("field", [att, lab, quiz1, quiz2, exam])` —
тухайн НЭГ талбарыг специйн заагаас `1..20`-оор доош (`low`) эсвэл дээш (`high`) гаргаж, бусад
талбарыг мужид нь (`st.fixed_dictionaries`) үүсгэнэ. #11 нь талбар бүрийг заагаас +15 хүртэл өргөн
мужаас үүсгээд `target(total)`-оор хайлтыг их нийлбэр рүү чиглүүлнэ.

### B1 — унасан гаралт ба хумисан сөрөг жишээ

```bash
pytest tests_hypothesis 2>&1 | tee results/hypothesis-bug.txt
```

Үр дүн: `2 failed, 15 passed` ([`results/hypothesis-bug.txt`](results/hypothesis-bug.txt))

```
FAILED tests_hypothesis/test_properties.py::test_total_score_field_error_contract[lab]
E       Failed: DID NOT RAISE <class 'ValueError'>
E       Failing test case: test_total_score_field_error_contract(
E           field='lab',
E           base={'att': 0, 'lab': 0, 'quiz1': 0, 'quiz2': 0, 'exam': 0},
E           side='high',
E           offset=1,
E       )

FAILED tests_hypothesis/test_properties.py::test_total_score_never_exceeds_100
E       assert 101 <= 100
E       Failing test case: test_total_score_never_exceeds_100(
E           att=1, lab=50, quiz1=10, quiz2=10, exam=30,
E       )
E       Highest target score: 103
```

**Спецификацитай харьцуулсан тайлбар:**
- Спец: *"лаб 0-40 … гадуур бол ValueError"*. Хумисан жишээ нь `lab = 40 + 1 = 41`, бусад бүх талбар 0 —
  заагаас **яг нэгээр** илүү утга. `calc.py` нь `if lab < 0 or lab > 50:` гэж шалгадаг тул 41-50
  мужийг хүчинтэй гэж хүлээн авч, `ValueError`-ийн оронд 41-ийг буцаана. Бусад 4 талбарын гэрээ
  (доод, дээд тал) ногоон — алдаа зөвхөн `lab`-ийн дээд заагт.
- Спец: *"Буцаах утга ҮРГЭЛЖ 0-100"*. Үүний үр дагавар: `lab` 41-50 үед бусад оноо дээд хязгаартаа
  ойр байвал нийлбэр 100-аас хэтэрнэ (`1+50+10+10+30 = 101`, хамгийн ихдээ 110).
- Hypothesis `field`, `side`, `offset`-ийг тус тусад нь хумисан нь алдааны **байрлал** (`lab`),
  **чиглэл** (`high`) ба **хэмжээг** (`+1`) шууд харуулсан.

> B1-ийн үед #9 нь доод/дээд талыг `side` параметрээр нэг тестэд шалгадаг байсан
> (`test_total_score_field_error_contract`, гаралт нь дээрх). B2-т доорх шалтгаанаар хоёр тест болгож салгав.

### B2 — сөрөг жишээг `@example` + `xfail(strict=True)`-ээр тогтоох

Олдсон жишээ зөвхөн `.hypothesis/` (gitignore-д) хавтсанд хадгалагддаг тул багшийн clone дээр
санамсаргүй үүсгэлт түүнийг дахин олохгүй байж болно. Иймд:

```python
@pytest.mark.parametrize("field", ["att",
    pytest.param("lab", marks=pytest.mark.xfail(strict=True, reason=BUG)),
    "quiz1", "quiz2", "exam"])
@given(base=valid_total_kwargs, offset=st.integers(min_value=1, max_value=20))
@example(base=ZEROS, offset=1)          # field='lab' → lab = 40 + 1 = 41
def test_total_score_field_error_contract_high(field, base, offset): ...

@example(att=1, lab=50, quiz1=10, quiz2=10, exam=30)    # нийлбэр 101
@pytest.mark.xfail(strict=True, reason="... нийлбэр 100-аас хэтэрнэ")
def test_total_score_never_exceeds_100(...): ...
```

`@example` нь санамсаргүй үүсгэлтээс өмнө үргэлж ажилладаг тул алдаа clone бүр дээр давтагдана.
`strict=True` нь `calc.py` засагдвал (XPASS) тестийг улаан болгож, xfail тэмдгийг арилгахыг сануулна.
`calc.py`-г засаагүй.

**Ажиглалт (xfail-ийн гаж нөлөө):** эхлээд B1-ийн нэг тестэд `lab`-ийг бүхэлд нь xfail болгоход
`@example` дээр шууд унаж, `lab`-ийн **доод** талын гэрээ (`lab < 0`) огт шалгагдахгүй болж,
`calc.py:63` (`raise ValueError("Лаб 0-40 хооронд")`) хамрагдаагүй ("Missing 63").
Иймд доод (9a, бүгд ногоон) ба дээд (9b, зөвхөн `lab` xfail) талыг салгасны дараа:

```bash
pytest tests_hypothesis --cov=calc --cov-branch --cov-report=term-missing \
       --cov-report=json:results/cov-hypothesis.json 2>&1 | tee results/pytest-hypothesis.txt
python covpct.py results/cov-hypothesis.json
```

Үр дүн: `20 passed, 2 xfailed` ([`results/pytest-hypothesis.txt`](results/pytest-hypothesis.txt))

```
results/cov-hypothesis.json: Line 39/39 = 100.0%  Branch 30/30 = 100.0%
```
