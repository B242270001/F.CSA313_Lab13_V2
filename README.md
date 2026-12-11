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

---

## Хэсэг C: LLM — хоёр AI-гийн уралдаан

| | AI 1 | AI 2 |
|---|---|---|
| Туслах / загвар | Claude Code — Claude Opus 5.5 | ChatGPT — GPT-6 |
| Огноо | 2026-12-09 | 2026-12-09 |
| Тест | [`tests_ai1/`](tests_ai1) | [`tests_ai2/`](tests_ai2) |
| Prompt бүртгэл | [`prompts/ai1.md`](prompts/ai1.md) | [`prompts/ai2.md`](prompts/ai2.md) |

AI бүрийн засваргүй эх хувилбарыг `prompts/`-д хадгалж, ажиллуулсан гаралтыг `results/ai*-raw.txt`-д
бичсэн (эдгээр файл `test_*.py` нэргүй тул `pytest` автоматаар цуглуулахгүй):

```bash
pytest prompts/ai1-original-test_calc.py 2>&1 | tee results/ai1-raw.txt       # 3 failed, 46 passed
pytest prompts/ai2-original-test_calc.py 2>&1 | tee results/ai2-raw.txt       # 4 failed, 102 passed
pytest prompts/ai2-original-iter2.py     2>&1 | tee results/ai2-iter2-raw.txt # 4 failed, 27 passed
```

### Засварын бүртгэл — улаан тест бүрийг спецификацитай тулгасан

| AI | Тест | Алдааны мөр | Аль нь буруу | Юу хийсэн |
|---|---|---|---|---|
| AI 1 | `test_letter_grade_rejects_string` | `TypeError: '<' not supported between instances of 'str' and 'int'` | **AI** — `"95"`-д `ValueError` хүлээсэн; специд str оролтын заалт байхгүй (hallucination) | **ХАССАН** |
| AI 1 | `test_gpa_rounds_to_two_decimals` | `assert 3.3333333333333335 == 3.33` | **AI** — "2 оронтой тоймлоно" гэж зохиосон; спец голч гэж л заасан (hallucination) | **ЗАССАН** → `test_gpa_not_rounded`, `pytest.approx(10/3)` |
| AI 1 | `test_total_score_out_of_range[(0,41,0,0,0)-Лаб]` | `Failed: DID NOT RAISE <class 'ValueError'>` | **КОД** — спец лаб 0-40, код `lab > 50` | үлдээж `xfail(strict=True)` |
| AI 2 | `test_total_score_invalid_inputs[5-41-5-5-15]` | `Failed: DID NOT RAISE <class 'ValueError'>` | **КОД** | `xfail(strict=True)` |
| AI 2 | `test_total_score_invalid_lab[40.01]`, `[41]`, `[50]` | `Failed: DID NOT RAISE <class 'ValueError'>` | **КОД** | `xfail(strict=True)` |
| AI 2 (д.2) | `test_total_score_never_exceeds_100_with_maximum_other_scores[40.01/41/45/50]` | `assert 100.00999999999999 <= 100`, `101`, `105`, `110 <= 100` | **КОД** (нийлбэр 100-аас хэтэрнэ). Нэмээд AI-гийн oracle дутуу: засагдсан кодод эдгээр оролт `ValueError` өгөх тул тест ERROR болох байсан | `try/except ValueError` нэмж ЗАССАН, 40.01-50-д `xfail(strict=True)` |

Үүнээс гадна тестийн гадна талын hallucination: GPT-6-ийн 1а хариу код нь тасарсан мөртлөө
байхгүй тестүүдийн үр дүнг "gpa() PASS, total_score() FAIL" гэж тайлагнасан ([`prompts/ai2.md`](prompts/ai2.md)).

**Нуугдсан алдааг барьсан тестийг нэг ч устгаагүй** — бүгд `xfail(strict=True)`-ээр тэмдэглэгдсэн.

### Хэмжүүрээр давталт — өмнө / дараа

```bash
pytest tests_ai1/test_calc_ai1.py --cov=calc --cov-branch --cov-report=term-missing \
       --cov-report=json:results/cov-ai1-before.json 2>&1 | tee results/pytest-ai1-before.txt
pytest tests_ai1 --cov=calc --cov-branch --cov-report=term-missing \
       --cov-report=json:results/cov-ai1-after.json 2>&1 | tee results/pytest-ai1-after.txt
# ai2 мөн адил (tests_ai2/test_calc_ai2.py → before, tests_ai2 → after)
python covpct.py results/cov-ai1-before.json   # гэх мэт
```

| Багц | Үе | Үр дүн | Line | Branch |
|---|---|---|---|---|
| AI 1 | өмнө (д.1, засварын дараа) | 47 passed, 1 xfailed | 39/39 = 100.0% | 30/30 = 100.0% |
| AI 1 | дараа (д.1 + д.2) | 61 passed, 5 xfailed | 39/39 = 100.0% | 30/30 = 100.0% |
| AI 2 | өмнө (д.1, засварын дараа) | 102 passed, 4 xfailed | 39/39 = 100.0% | 30/30 = 100.0% |
| AI 2 | дараа (д.1 + д.2) | 129 passed, 8 xfailed | 39/39 = 100.0% | 30/30 = 100.0% |

(эх: `results/pytest-ai{1,2}-{before,after}.txt`, `results/covpct-ai{1,2}-{before,after}.txt`)

Давталтын өмнө ч `term-missing`-ийн **Missing багана хоосон** байсан тул "дутуу мөр"-ийг AI-д хэлэх
боломжгүй байв. Иймд 2-р prompt-д хамралтад харагддаггүй дутагдлыг (дээд заагийн хүчинтэй тал,
"үргэлж 0-100" инвариантын хослол, truthy `has_violation`, метаморф шинж) хэлсэн. Хамралт өөрчлөгдөөгүй
ч алдааг барьсан тест AI 1-д 1 → 5, AI 2-т 4 → 8 болж, инвариант зөрчлийг (нийлбэр 110 хүртэл) шууд баталсан.

### Асуулт: аль нэг AI нуугдсан алдааг олсон уу?

**Хоёулаа олсон.** Спецификаци docstring-д байсан тул AI нь "лаб 0-40" гэсэн заалтаас `lab=41`
зааг утгыг гаргаж, `ValueError` хүлээсэн тест бичсэн — тэр тест одоогийн кодон дээр унасан.
GPT-6 бүр тест бичихээс өмнө кодыг спецтэй харьцуулж уншаад алдааг нэрлэсэн. Спецификацигүйгээр
AI нь Pynguin шиг кодын одоогийн зан төлөвийг (`lab > 50`) "зөв" гэж үзэж хуулах байсан:
oracle байхгүй бол "буруу"-г таних эх сурвалж байхгүй.

---

## Харьцуулалт

Тоо бүр `results/`-ийн JSON-оос `covpct.py`-гоор (AI багцууд — давталтын дараах).

| Арга | Line % | Branch % | Нуугдсан алдааг олсон уу? |
|---|---|---|---|
| Pynguin | 97.4 (38/39) | 96.7 (29/30) | **Үгүй** — regression assertion, oracle байхгүй; `lab` 41-50 мужийг огт үүсгээгүй |
| Hypothesis | 100.0 (39/39) | 100.0 (30/30) | **Тийм** — `lab=41` (талбар бүрийн алдааны гэрээ), `(1,50,10,10,30) → 101` (инвариант) |
| AI 1 (Claude Opus 5.5) | 100.0 (39/39) | 100.0 (30/30) | **Тийм** — `lab=41` зааг утга; д.2-т `lab` 40.01/45/50, нийлбэр 110 |
| AI 2 (ChatGPT GPT-6) | 100.0 (39/39) | 100.0 (30/30) | **Тийм** — `lab=40.01/41/50`; д.2-т нийлбэр 100.01-110; кодыг уншаад ч шууд нэрлэсэн |

Эх: `results/covpct-pynguin.txt`, `covpct-hypothesis.txt`, `covpct-ai1-after.txt`, `covpct-ai2-after.txt`.

## Дүгнэлт

Pynguin бараг бүрэн хамралтыг (Line 97.4%, Branch 96.7%) хүний оролцоогүй хамгийн хурдан гаргасан
ч assertion нь одоогийн зан төлөвийг л хадгалдаг тул нуугдсан алдааг олоогүй — спецификацигүй legacy
кодонд regression-ы суурь сүлжээ болгоход л тохиромжтой. Hypothesis спецификацийн шинж чанарыг шууд
кодлодог тул алдааг олж, shrinking нь `field='lab', side='high', offset=1` гэж алдааны байрлал, чиглэл,
хэмжээг хамгийн жижиг жишээгээр харуулсан нь оношлоход хамгийн үнэ цэнэтэй байв. Гэхдээ үр дүн нь
шинж чанар ба мужийг хэрхэн сонгохоос шууд хамаарсан: "бусад талбар мужид, нэг талбар гадуур" гэсэн
алдааны гэрээ алдааг шууд олсон бол "үргэлж 0-100" инвариант зөвхөн `target()`-ээр хайлтыг
чиглүүлсний дараа олдсон. LLM-үүд спецификацаас зааг утгыг хурдан гаргаж, уншигдахуйц `parametrize`
тест бичиж, хоёулаа алдааг барьсан ч hallucination гаргасан (байхгүй `ValueError`, зохиомол тоймлол,
байхгүй тестийн үр дүнг тайлагнах, `ValueError`-ийг тооцоогүй oracle) тул хүн заавал ажиллуулж,
спецтэй тулгаж ангилах шаардлагатай. Дөрвөн багцын гурав нь Line/Branch 100%, Pynguin 97% байсан ч
алдааг олсон эсэх нь хамралтаас огт хамаараагүй: `lab > 50` нөхцөлийн хоёр салаа хоёулаа ажилласан ч
`40 < lab ≤ 50` мужийг шалгаагүй бол алдаа далд үлдэнэ. Энэ нь Лекц 9 (JaCoCo), 11-ийн дүгнэлттэй
нийцэж байна — хамралт нь мөр, салаа *ажилласан* эсэхийг хэмждэг, *үр дүнг зөв шалгасан* эсэхийг
хэмждэггүй; иймд түүнийг зорилго биш доод шалгуур гэж үзэж, oracle-ийн чанар, mutation score-оор
нөхөх хэрэгтэй. Иймээс тодорхой спецификацитай шинэ бизнес логикт LLM (зааг утга, жишээнд суурилсан
тест) + Hypothesis (инвариант, алдааны гэрээ) хослолыг, спецификацигүй хуучин кодыг өөрчлөхийн өмнө
Pynguin-ийг regression хамгаалалт болгон ашиглана.

## Бүтэц

```
calc.py                 # бай модуль (Starter-аас хойш өөрчлөөгүй)
requirements.txt, pyproject.toml, covpct.py, .gitignore   # starter
tests_pynguin/          # A — Pynguin-ий үүсгэсэн тест
tests_hypothesis/       # B — шинж чанарт суурилсан тест (2 нь xfail — алдааны сөрөг жишээ)
tests_ai1/              # C — Claude (давталт 1, 2)
tests_ai2/              # C — GPT-6 (давталт 1, 2)
prompts/                # ai1.md, ai2.md (prompt бүртгэл) + AI-гийн засваргүй эх код
results/                # бүх ажиллуулалтын бүтэн гаралт ба хамралтын JSON
```

Шалгах:

```bash
git diff Starter HEAD -- calc.py   # хоосон
pytest -q                          # бүгд passed, xfail-ээр тэмдэглэсэн нь xfailed
```
