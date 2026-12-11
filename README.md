# Лаб 13 — Автомат тест үүсгэлт: Pynguin, Hypothesis, LLM

- **Овог нэр:** __NAME__
- **Оюутны код:** __STUDENT_ID__

```
$ python3 --version
Python 3.14.8
$ pip freeze | grep -iE "pynguin|hypothesis|pytest|mutmut"
hypothesis==6.170.36
mutmut==3.10.0
pynguin==0.48.0
pytest==8.4.2
pytest-cov==7.1.0
```

**Орчин:** Windows 11 + Python 3.14.8 venv. WSL Ubuntu-д `python3.14-venv` багцыг apt-аар суулгах үед
сүлжээний алдаа гарсан тул Windows дээр ажиллуулав. Pynguin-ийг Windows дээр ажиллуулахын тулд 2 тохиргоо нэмсэн:
`PYTHONUTF8=1` (Монгол текстийг cp1252-аар бичих гэж унадаг байсан) ба
`--filter-assertions-in-subprocess False` (Windows-д `fork` байхгүй тул assertion шүүлтийн subprocess
`cannot pickle 'itertools.count'` гэж унадаг). Энэ нь тестийн хайлтад нөлөөлөхгүй, зөвхөн assertion шүүлтийг
нэг процесст хийнэ. `calc.py` өөрчлөгдөөгүй (`git diff Starter HEAD -- calc.py` хоосон).

Бүх тестийг ажиллуулах:

```
python -m pytest tests_pynguin tests_hypothesis tests_ai1 tests_ai2
```

---

## Хэсэг A — Pynguin (хайлтад суурилсан)

```
PYNGUIN_DANGER_AWARE=1 PYTHONUTF8=1 pynguin --project-path . --module-name calc \
    --output-path tests_pynguin --maximum-search-time 60 --filter-assertions-in-subprocess False -v \
    2>&1 | tee results/pynguin-run.txt
pytest tests_pynguin --cov=calc --cov-branch --cov-report=term-missing \
    --cov-report=json:results/cov-pynguin.json 2>&1 | tee results/pytest-pynguin.txt
python covpct.py results/cov-pynguin.json
```

Үр дүн (`results/pytest-pynguin.txt`, `results/covpct-pynguin.txt`): **21 тест — 18 passed, 3 xfailed.**

```
results/cov-pynguin.json: Line 33/39 = 84.6%  Branch 24/30 = 80.0%
```

Хамрагдаагүй мөрүүд: `51, 53, 55` (scholarship-ийн 100/70/50 гаралт) ба `66-68` (total_score-ийн шалгалтын
шалгуур ба `return`) — Pynguin total_score-ийг нэг ч удаа амжилттай (хүчинтэй оролтоор) дуудаж чадаагүй.

### Үүссэн тестүүдийн ажиглалт

1. **`test_3`** — `var_15 = calc_.gpa(scores={3, False})`, `assert var_15 == pytest.approx(0.0, ...)`,
   дараа нь `scholarship(gpa_val=0.0, credits=0.0, has_violation=0.0) == 0`. Assertion нь **одоогийн
   буцаасан утгыг** л тэмдэглэсэн (regression маяг): `{3, False}` гэсэн *set* (жагсаалт биш) оруулахад 3 → F,
   False → F тул 0.0. Хүн ийм тест бичихгүй — хүн спекээс «A,B оноо → 3.5» гэх мэт утга сонгож хүлээлтийг
   спекээс гаргана. Pynguin-д oracle байхгүй тул «юу гарсан нь зөв» гэж үздэг.
2. **`test_9`** — `total_score(att=False, lab=1996, quiz1=[], quiz2=object, exam=repr)` → `pytest.raises(ValueError)`.
   Төрөл холилдсон утгагүй оролт; ValueError нь `lab > 50` шалгуураас гарсан. Pynguin lab=1996 гэх мэт
   хол утга сонгосон тул 41–50 завсрыг хэзээ ч туршаагүй.
3. **`test_16`** — `gpa(scores=[62, 2222])` → ValueError. Энэ нь алдааны гэрээг зөв баталсан цөөн тестийн нэг,
   гэхдээ санамсаргүйгээр (2222 > 100).

**xfail(strict=True)-ийн жишээ — `test_5`:** `total_score(att=True, lab=1, quiz1=None, ...)`. `None < 0`
харьцуулалт `TypeError` өгдөг. Pynguin ValueError-ээс өөр exception гарахад «хүлээгдээгүй exception»
гэж тестийг `xfail(strict=True)` болгож хадгалдаг. Энэ нь **алдаа олсон гэсэн үг биш**: `None` нь спекийн
дагуу хүчинтэй оролт биш, TypeError гарах нь хэвийн Python зан төлөв. Pynguin зөвхөн «ийм дуудлага унадаг»
гэдгийг тэмдэглэсэн.

### Pynguin нуугдсан алдааг олсон уу?

**Үгүй.** Нуугдсан алдаа нь `calc.py:62` — `lab > 50` гэж шалгадаг, спек 0–40, тиймээс lab=41..50 хүлээж
аваад нийт оноо 100-аас давж болно. Pynguin-ийн assertion-ууд одоогийн зан төлөвийг тэмдэглэдэг тул «буруу»
гэж хэлэх чадваргүй. Хэрэв lab=45 гэх тест үүссэн бол `assert var == 105` гэж алдаатай утгыг «зөв» болгон
хадгалах байсан. Энэ ажиллуулалтад lab 41–50 утга огт үүсээгүй тул алдааг «зөв» гэж assert хийсэн тест
байхгүй (тест бүрийг шалгасан). 84.6%/80% хамралт нь мөрүүд ажилласныг л харуулна — үр дүн зөв эсэхийг
шалгаагүй тул алдаа олдсон гэсэн үг огт биш.

---

## Хэсэг B — Hypothesis (шинж чанарт суурилсан)

`tests_hypothesis/test_properties.py` — **16 тест**, 5 өөр төрөл:

| Төрөл | Тестүүд |
|---|---|
| Гаралтын олонлог | `test_letter_grade_in_valid_set`, `test_scholarship_output_set` |
| Муж / инвариант | `test_gpa_in_range_and_is_mean`, `test_total_score_range_and_sum` |
| Монотон | `test_letter_grade_monotone`, `test_scholarship_monotone_in_gpa` |
| Метаморф | `test_gpa_permutation_and_duplication`, `test_total_score_metamorphic_increase` |
| Алдааны гэрээ | `test_letter_grade_error_contract`, `test_gpa_empty_raises`, `test_scholarship_error_contract`, `test_total_score_error_contract_per_field` (×5 талбар) |

**Алдааны гэрээг талбар бүрд:** `test_total_score_error_contract_per_field` нь 5 талбараар parametrize
хийгдсэн; тухайн НЭГ талбарыг спекийн мужаас доош (`lo - off`) ЭСВЭЛ дээш (`hi + off`) гаргаж, бусдыг
мужид нь үүсгэнэ. `off` нь 1..1000 бүхэл ба 1e-6..1000 бутархай — тиймээс заагийн ойролцоо жижиг хазайлтыг
ч хамарна.

### Унасан гаралт (`results/hypothesis-bug.txt`)

```
FAILED tests_hypothesis/test_properties.py::test_total_score_error_contract_per_field[lab]
E       Failed: DID NOT RAISE <class 'ValueError'>
E       Failing test case: test_total_score_error_contract_per_field(
E           field='lab',
E           vals={'att': 0,
E               'lab': 0,
E               'quiz1': 0,
E               'quiz2': 0,
E               'exam': 0},  # or any other generated value
E           side='high',
E           off=1,
E       )
======================== 1 failed, 15 passed in 17.76s ========================
```

**Хумисан сөрөг жишээ:** `field='lab', side='high', off=1` → `total_score(att=0, lab=41, quiz1=0, quiz2=0, exam=0)`.
Спек: «лаб 0-40; гадуур бол ValueError». Код (`calc.py:62`) `lab > 50` гэж шалгадаг тул 41 нь хүлээн
авагдаж 41 буцаана. lab=50, бусад нь дээд утгатай үед нийт 110 болж «буцаах утга ҮРГЭЛЖ 0-100» гэсэн
инвариантыг ч зөрчинө. Hypothesis хамгийн жижиг (заагаас +1) жишээ рүү хумисан нь алдаа яг 40-өөс эхэлж
байгааг шууд харуулна.

### Тогтоолт ба хамралт

Тестэд `@example(vals={...0...}, side="high", off=1)` нэмж, зөвхөн `lab` параметрт
`@pytest.mark.xfail(strict=True, reason="calc.py:62 lab > 50 ...")` тавьсан. `.hypothesis/` gitignore-д тул
clone дээр санамсаргүй үүсгэлт алдааг дахин олохгүй байж болно; `@example` нь үргэлж ажиллана.
`.hypothesis/`-ийг устгаад ажиллуулж шалгасан (`results/pytest-hypothesis.txt`): **15 passed, 1 xfailed.**

```
results/cov-hypothesis.json: Line 38/39 = 97.4%  Branch 29/30 = 96.7%
```

Хамрагдаагүй ганц мөр `63` (`raise ValueError("Лаб 0-40 хооронд")`): `lab` параметрийн тест
`@example` дээр шууд унадаг (xfail) тул Hypothesis санамсаргүй lab < 0 жишээ рүү очдоггүй.

---

## Хэсэг C — LLM: хоёр AI-гийн уралдаан

| | AI 1 | AI 2 |
|---|---|---|
| Загвар | Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Claude Haiku 5.5 (`claude-haiku-5-5`) |
| Орчин | Claude Code — шинэ, контекстгүй агент | Claude Code — шинэ, контекстгүй агент |
| Prompt | `prompts/ai1.md` | `prompts/ai2.md` |
| Багц | `tests_ai1/test_calc.py` | `tests_ai2/test_calc.py` |

Анхны prompt нь лабын жишээ prompt, нуугдсан алдааны талаар сануулга өгөөгүй. AI бүр calc.py-г
(толгойн спецификацитай нь) уншсан.

### Засварын бүртгэл

Анхны ажиллуулалт: AI 1 — 2 failed, 71 passed (`results/pytest-ai1-raw.txt`);
AI 2 — 3 failed, 65 passed (`results/pytest-ai2-raw.txt`). Давталтын дараа AI 1 — 15 шинэ улаан.

| AI | Тест | Алдааны мөр | Аль нь буруу | Юу хийсэн |
|---|---|---|---|---|
| AI 1 | `test_total_score_out_of_range[args3]` — `(5, 41, 5, 5, 15)` | `DID NOT RAISE ValueError` | **Код** (`calc.py:62` lab > 50, спек 0-40) | Үлдээв, `xfail(strict=True)` |
| AI 1 | `test_total_score_out_of_range[args4]` — `(5, 50, 5, 5, 15)` | `DID NOT RAISE ValueError` | **Код** | Үлдээв, `xfail(strict=True)` |
| AI 2 | `test_gpa_is_average_of_grade_points[scores4-3.5]` — `[89.99, 79.99] → 3.5` | `assert 2.5 == 3.5` | **AI** (hallucination: 89.99→B=3, 79.99→C=2, голч 2.5) | Хүлээлтийг 2.5 болгож ЗАСАВ |
| AI 2 | `test_total_score_component_out_of_range_raises[lab-above-40]` — lab=41 | `DID NOT RAISE ValueError` | **Код** | Үлдээв, `xfail(strict=True)` |
| AI 2 | `test_total_score_component_out_of_range_raises[lab-at-50]` — lab=50 | `DID NOT RAISE ValueError` | **Код** | Үлдээв, `xfail(strict=True)` |
| AI 1 (давталт) | `test_total_score_invariant_all_boundary_combinations[(0, 41, 0, 0, 0)]` гэх мэт 15 тест (lab=41, бусад нь мужид, нийлбэр ≤ 100) | `DID NOT RAISE ValueError` | **Код** — assertion зөв; харин AI xfail тэмдгийг зөвхөн `sum > 100` үед тавьсан нь буруу | Assertion-ийг хөндөөгүй; xfail нөхцөлийг «lab=41 ба бусад нь мужид» болгож засав |

Алдааг барьсан тестүүдийн нэгийг ч устгаагүй.

### Хэмжүүрээр давталт

Анхны багц (засварын дараа) аль хэдийн 100% хамралттай байсан тул term-missing-ийн «Missing» багана хоосон.
Давталтын prompt-д энэ гаралтыг өгч, хамралт харуулдаггүй газруудад (float заагууд, int/float холимог,
талбар бүрийн заагийн дотор/гадна, бүх заагийн хослолд 0–100 инвариант) нэмэлт тест бичүүлэв (`prompts/*.md`).

| AI | Өмнө (`*-before`) | Дараа (`*-after`) |
|---|---|---|
| AI 1 | 73 тест (71 passed, 2 xfailed) · Line 39/39 = 100.0% · Branch 30/30 = 100.0% | 408 тест (388 passed, 20 xfailed) · Line 39/39 = 100.0% · Branch 30/30 = 100.0% |
| AI 2 | 68 тест (66 passed, 2 xfailed) · Line 39/39 = 100.0% · Branch 30/30 = 100.0% | 120 тест (115 passed, 5 xfailed) · Line 39/39 = 100.0% · Branch 30/30 = 100.0% |

Хамралтын тоо өөрчлөгдөөгүй ч алдааг барьсан тестийн тоо өссөн (AI 1: 2 → 20, AI 2: 2 → 5) — хамралт
дээд хэмжээндээ хүрсний дараа шинэ тест нь «мөр ажиллуулах» биш «өөр утгаар шалгах» үнэ цэнэтэй болно.

### AI нуугдсан алдааг олсон уу?

**Тийм, хоёулаа.** Хоёр AI хоёулаа спекийн «лаб 0-40» мөрөөс заагийн тест (41, 50) бичиж, `lab > 50`
шалгуурын зөрүүг өөрийн тайлбартаа ч дурдсан. Энэ нь **спецификацийг өгсөн учраас** л боломжтой болсон:
LLM хүлээгдэх утгыг кодоос биш docstring-ийн спекээс гаргасан. Спекгүйгээр зөвхөн кодыг өгвөл AI
`lab > 50`-г «зөв» гэж үзээд 50/51 заагийн тест бичих байсан — Pynguin-тай адил одоогийн зан төлөвийг
баталгаажуулах байсан. Нөгөө талаас AI 2 GPA-г буруу бодсон (hallucination) тул AI тест бүрийг спекээр
шүүх шаардлагатай.

---

## Харьцуулалт ба дүгнэлт

Тоонууд `results/cov-*.json`-оос (`covpct.py`), AI-д давталтын дараах (`*-after.json`):

| Арга | Line % | Branch % | Нуугдсан алдааг олсон уу? |
|---|---|---|---|
| Pynguin | 84.6% (33/39) | 80.0% (24/30) | Үгүй |
| Hypothesis | 97.4% (38/39) | 96.7% (29/30) | Тийм — талбар бүрийн алдааны гэрээ, сөрөг жишээ lab=41 |
| AI 1 (Claude Sonnet 5.5) | 100.0% (39/39) | 100.0% (30/30) | Тийм — lab=41, lab=50 |
| AI 2 (Claude Haiku 5.5) | 100.0% (39/39) | 100.0% (30/30) | Тийм — lab=41, lab=50 (гэхдээ GPA-д 1 hallucination) |

**Дүгнэлт.** Pynguin oracle-гүй тул кодын одоогийн зан төлөвийг тэмдэглэдэг regression тест үүсгэдэг; хүний
оролцоогүйгээр 85%-ийн хамралт өгсөн ч нуугдсан алдааг олоогүй, олсон бол ч «зөв» гэж хадгалах байсан.
Hypothesis нь бидний бичсэн шинж чанараар (спекийг код болгосон oracle) шалгадаг тул алдааг олж, хамгийн
жижиг сөрөг жишээ (lab=41) хүртэл хумисан нь оношлогоог маш хялбар болгосон. Гэхдээ Hypothesis зөвхөн бидний
бичсэн шинжийг шалгана: зөвхөн «буцаах утга 0–100» эсвэл зөвхөн мужийн доторх оролт үүсгэсэн бол алдаа
олдохгүй байсан — талбар бүрийг тусад нь мужаас гаргасан нь шийдвэрлэх ач холбогдолтой байв.
LLM-ууд спекийг уншаад заагийн утгуудыг маш хурдан, 100% хамралттай бичиж, алдааг шууд олсон боловч AI 2
GPA-г буруу бодож, AI 1 xfail нөхцөлийг буруу тавьсан тул гаралтыг хүн спекээр шалгах шаардлагатай.
Хамралт өндөр байх нь алдаа олдоно гэсэн үг биш: Лекц 9, 11-ийн адил line/branch хамралт мөр ажилласныг
л хэмжинэ, assertion хүчтэй эсэхийг хэмждэггүй — Pynguin 85% хамралттай ч алдааг алдсан бол AI-ийн
давталт хамралтыг өөрчлөөгүй ч алдаа барих тестийн тоог 10 дахин өсгөсөн.
Алдааны мөр (`calc.py:62`) бүх аргад «хамрагдсан» байсан ч зөвхөн oracle (спек) ашигласан аргууд л алдааг
барьсан — mutation testing (Лекц 11) нь хамралтаас илүү сайн хэмжүүр болох шалтгаан энэ.
Тиймээс Pynguin-ийг спекгүй legacy кодонд regression сүлжээ болгон, Hypothesis-ийг тодорхой инвариант,
гэрээтэй (тооцоолол, parser, serialization) модульд, LLM-ийг спек/docstring сайн бичигдсэн төслийн анхны
тестийн багцыг хурдан үүсгэхэд, харин гаралтыг заавал хянах нөхцөлтэйгээр хэрэглэнэ.
