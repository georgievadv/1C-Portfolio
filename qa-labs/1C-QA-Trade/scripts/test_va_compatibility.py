import json
import re
import unittest
from pathlib import Path
from gherkin.parser import Parser

ROOT = Path(__file__).resolve().parents[1]
FOCUS_STEP = 'я делаю клик по заголовку Vanessa Automation'
FOCUS_PROCESS_STEP = 'я активизирую процесс "$PIDМенеджераТестирования$"'
FOCUS_PID_STEP = 'я запоминаю ид процесса менеджера тестирования в "PIDМенеджераТестирования"'
FOCUS_KEY_STEP = 'я нажимаю сочетание клавиш "Alt+{TAB}"'
PATTERNS = [re.escape(FOCUS_KEY_STEP), r'я активизирую окно текущего клиента тестирования', re.escape(FOCUS_PROCESS_STEP), re.escape(FOCUS_PID_STEP), FOCUS_STEP, r'Пауза \d+(?:[.,]\d+)?', r"""из выпадающего списка "[^"]+" я выбираю точное значение (?:"[^"]+"|'[^']+')""", r"""элемент формы "[^"]+" стал равен (?:"[^"]+"|'[^']+')""", r'в таблице "[^"]+" я нажимаю на кнопку "[^"]+"', r'в таблице "[^"]+" из выпадающего списка "[^"]+" я выбираю по строке "[^"]+"', r'в таблице "[^"]+" в поле "[^"]+" я ввожу текст "[^"]+"', r'в таблице "[^"]+" я завершаю редактирование строки', r'таблица "[^"]+" стала равной:', r'в панели функций я выбираю "[^"]+"', r'в открытой форме я нажимаю на кнопку с заголовком "[^"]+"', r'элементы формы присутствуют на форме', r'В панели разделов я выбираю "[^"]+"', r'Я запоминаю значение выражения .+ в переменную "[^"]+"', r'Я запускаю сценарий открытия TestClient или подключаю уже существующий', r'Я закрыл все окна клиентского приложения', r'Я открываю основную форму списка документа "[^"]+"', r'открылось окно "[^"]+"', r"выражение внутреннего языка '.+' Истинно", r'я выполняю код встроенного языка(?: на сервере \(Расширение\))?']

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
            for child in doc["feature"]["children"]:
                if "scenario" not in child:
                    continue
                scenario = child["scenario"]
                steps = [s["text"] for s in scenario["steps"] if s["keyword"].strip() != "*"]
                with self.subTest(file=path.name, scenario=scenario["name"]):
                    if steps[-1] == "Пауза 1" and steps[-2] == FOCUS_KEY_STEP:
                        self.assertEqual(steps[-4:], ["я активизирую окно текущего клиента тестирования", "Пауза 1", FOCUS_KEY_STEP, "Пауза 1"])
                        self.assertEqual(steps.count(FOCUS_KEY_STEP), 1)
                        continue
                    self.assertIn(steps[-1], (FOCUS_STEP, FOCUS_PROCESS_STEP))
                    self.assertEqual(steps.count(FOCUS_STEP) + steps.count(FOCUS_PROCESS_STEP), 1)
                    if steps[-1] == FOCUS_PROCESS_STEP:
                        self.assertEqual(steps[-2], FOCUS_PID_STEP)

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
                    self.assertEqual(steps[-1], FOCUS_STEP)
                    self.assertEqual(steps[-2], "выражение внутреннего языка 'Контекст.Результат = " + str(case["expected"]) + "' Истинно")
                    self.assertGreater(len(steps), len(case["inputs"]) + 1)
