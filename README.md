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
