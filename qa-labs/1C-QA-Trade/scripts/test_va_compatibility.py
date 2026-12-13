import json
import re
import unittest
from pathlib import Path
from gherkin.parser import Parser

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = [r'Я запускаю сценарий открытия TestClient или подключаю уже существующий', r'Я закрыл все окна клиентского приложения', r'Я открываю основную форму списка документа "[^"]+"', r'открылось окно "[^"]+"', r"выражение внутреннего языка '.+' Истинно", r'я выполняю код встроенного языка(?: на сервере \(Расширение\))?']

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
                            self.assertTrue(any(re.fullmatch(p, step["text"], flags=re.I) for p in PATTERNS), step["text"])
                            if "docString" in step:
                                self.assertEqual(step["docString"].get("mediaType"), "bsl")
                                self.assertNotRegex(step["docString"]["content"], r"<(?:metadata|number|posted)>")
                        count += 1
        self.assertGreater(count, 0)
        print(f"VA 1.2.043.47 step forms: {count} checked")
