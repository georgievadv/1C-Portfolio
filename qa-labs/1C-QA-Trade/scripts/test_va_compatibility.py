import json
import re
import unittest
from pathlib import Path
from gherkin.parser import Parser

ROOT = Path(__file__).resolve().parents[1]
FOCUS_STEPS = ["я активизирую окно текущего клиента тестирования","я нажимаю сочетание клавиш \"Alt+Tab\""]
PATTERNS = [r'я запоминаю значение поля "[^"]+" как "[^"]+"', r'таблица "[^"]+" содержит (?:только указанные )?строки по шаблону:', r'В текущем окне я нажимаю кнопку командного интерфейса "[^"]+"', *(re.escape(s) for s in FOCUS_STEPS), r'Пауза \d+(?:[.,]\d+)?', r"""из выпадающего списка "[^"]+" я выбираю точное значение (?:"[^"]+"|'[^']+')""", r"""элемент формы "[^"]+" стал равен (?:"[^"]+"|'[^']+')""", r'в таблице "[^"]+" я нажимаю на кнопку "[^"]+"', r'в таблице "[^"]+" из выпадающего списка "[^"]+" я выбираю по строке "[^"]+"', r'в таблице "[^"]+" в поле "[^"]+" я ввожу текст "[^"]+"', r'в таблице "[^"]+" я завершаю редактирование строки', r'таблица "[^"]+" стала равной:', r'в панели функций я выбираю "[^"]+"', r'в открытой форме я нажимаю на кнопку с заголовком "[^"]+"', r'элементы формы присутствуют на форме', r'В панели разделов я выбираю "[^"]+"', r'Я запоминаю значение выражения .+ в переменную "[^"]+"', r'Я запускаю сценарий открытия TestClient или подключаю уже существующий', r'Я закрыл все окна клиентского приложения', r'Я открываю основную форму списка документа "[^"]+"', r'открылось окно "[^"]+"', r"выражение внутреннего языка '.+' Истинно", r'я выполняю код встроенного языка(?: на сервере \(Расширение\))?']


# Additional step forms exercised in CT-001, CT-002 and CT-003 on VA 1.2.043.47.
# This is a local allowlist, not a complete Vanessa step registry.
QUOTED = r"""(?:"[^"]+"|'[^']+')"""
PATTERNS += [
    rf'В командном интерфейсе я выбираю {QUOTED} {QUOTED}',
    rf'я нажимаю на кнопку с именем {QUOTED}',
    rf'в поле с именем {QUOTED} я ввожу текст {QUOTED}',
    rf'из выпадающего списка с именем {QUOTED} я выбираю точное значение {QUOTED}',
    rf'я жду закрытия окна {QUOTED} в течение \d+ секунд',
    rf'я жду, что таблица {QUOTED} станет содержать строки в течение \d+ секунд:',
    r'я закрываю все окна клиентского приложения',
    rf'в логе сообщений TestClient есть строка по шаблону {QUOTED}',
    rf'в таблице {QUOTED} я перехожу к строке:',
    rf'в таблице {QUOTED} я выбираю текущую строку',
]

class VACompatibilityChecks(unittest.TestCase):
    def test_target_version(self):
        profile = json.loads((ROOT / "settings/va-profile.json").read_text(encoding="utf-8-sig"))
        self.assertEqual(profile["vanessa_automation"], "1.2.043.47")

    def test_known_step_forms(self):
        count = 0
        for path in sorted((ROOT / "features").rglob("*.feature")):
            doc = Parser().parse(path.read_text(encoding="utf-8-sig"))
            for child in doc["feature"]["children"]:
                for node in child.values():
                    for step in node.get("steps", []):
                        with self.subTest(file=path.name, line=step["location"]["line"]):
                            if step["keyword"].strip() == "*":
                                self.assertTrue(step["text"].strip())
                                continue  # Turbo Gherkin group heading, not an executable step.
                            self.assertTrue(any(re.fullmatch(p, step["text"], flags=re.I) for p in PATTERNS), step["text"])
                            self.assertNotRegex(step["text"], r"<[A-Za-z_][A-Za-z_0-9]*>", "Unresolved outline parameter")
                            if "docString" in step:
                                self.assertEqual(step["docString"].get("mediaType"), "bsl")
                                self.assertNotRegex(step["docString"]["content"], r"<(?:metadata|number|posted)>")
                        count += 1
        self.assertGreater(count, 0)
        print(f"VA 1.2.043.47 step forms: {count} checked")

    def test_return_focus(self):
        for path in sorted((ROOT / "features").rglob("*.feature")):
            doc = Parser().parse(path.read_text(encoding="utf-8-sig"))
            area = path.relative_to(ROOT / "features").parts[0]
            needs_focus = area in ("ui", "integration")
            for child in doc["feature"]["children"]:
                if "scenario" not in child:
                    continue
                scenario = child["scenario"]
                steps = [s["text"] for s in scenario["steps"] if s["keyword"].strip() != "*"]
                with self.subTest(file=path.name, scenario=scenario["name"]):
                    if needs_focus:
                        # UI scenarios may finish by closing client windows instead of switching focus.
                        closes_windows = area == "ui" and steps[-1:] == ["я закрываю все окна клиентского приложения"]
                        if closes_windows:
                            self.assertTrue(all(step not in steps for step in FOCUS_STEPS))
                        else:
                            self.assertEqual(steps[-2:], FOCUS_STEPS)
                            for step in FOCUS_STEPS:
                                self.assertEqual(steps.count(step), 1)
                    else:
                        self.assertTrue(all(step not in steps for step in FOCUS_STEPS))

    def test_expanded_model_cases(self):
        data = json.loads((ROOT / "test_data/cases.json").read_text(encoding="utf-8-sig"))
        for rule in data:
            path = ROOT / "features/model" / (rule["key"] + ".feature")
            doc = Parser().parse(path.read_text(encoding="utf-8-sig"))
            scenarios = [child["scenario"] for child in doc["feature"]["children"] if "scenario" in child]
            self.assertEqual(len(scenarios), len(rule["cases"]), rule["key"])
            for scenario, case in zip(scenarios, rule["cases"]):
                with self.subTest(case=case["id"]):
                    self.assertIn("@" + case["id"].replace("-", "_"), [tag["name"] for tag in scenario["tags"]])
                    self.assertFalse(scenario.get("examples"))
                    steps = [s["text"] for s in scenario["steps"] if s["keyword"].strip() != "*"]
                    for step, value in zip(steps, case["inputs"]):
                        self.assertTrue(step.startswith("Я запоминаю значение выражения '" + str(value) + "' в переменную "), step)
                    self.assertEqual(steps[-1], "выражение внутреннего языка 'Контекст.Результат = " + str(case["expected"]) + "' Истинно")
                    self.assertGreater(len(steps), len(case["inputs"]) + 1)
