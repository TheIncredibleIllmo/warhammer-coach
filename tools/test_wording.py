"""Tests for the checker of the words the player reads."""
import tempfile
import unittest
from pathlib import Path

if __package__:
    from .wording import check, files_in, pairs_cs, problems, read
else:
    from wording import check, files_in, pairs_cs, problems, read


class WordingTests(unittest.TestCase):
    def test_reads_a_pair_with_quotes_and_nested_texts(self):
        code = 'x = T($"Move {unit.Move}\\" and {Dice("one")}.", $"Mueve {unit.Move}\\" y {Dice("one")}.");'
        self.assertEqual([(1, 'Move {unit.Move}" and {Dice("one")}.', 'Mueve {unit.Move}" y {Dice("one")}.')], list(pairs_cs(code)))

    def test_reads_a_pair_over_two_lines(self):
        self.assertEqual([(2, "Tea", "Té")], list(pairs_cs('\nT("Tea",\n   "Té")')))

    def test_finds_hard_wording(self):
        for language, text in (("en", "Roll one die."), ("en", "Die"), ("en", "Roll this die again."), ("en", "A six-sided die."), ("en", "It is 1 better to hit."), ("en", "A wound it would lose."),
                               ("es", "Hiere con 1 menos."), ("es", "La herida que perdería."), ("en", "tea " * 21), ("es", "té " * 21)):
            with self.subTest(text=text):
                self.assertEqual(1, len(list(problems(language, text))))

    def test_leaves_good_wording_alone(self):
        for language, text in (("en", "Roll 1 dice. Add 1 to the roll."), ("en", "The soldiers die in the story."), ("en", "A unit dies before the next phase."), ("en", "Your models can die here."), ("en", "They could die."), ("en", "People die in a war."), ("es", "Tira 1 dado. Suma 1."),
                               ("en", "tea " * 19 + "tea. " + "tea " * 19 + "tea."), ("en", "Hits on {die} or more.")):
            with self.subTest(text=text):
                self.assertEqual([], list(problems(language, text)))

    def test_checks_files_of_each_kind(self):
        cases = {
            "A.cs": ('T("Roll 2 dice.", "Tira 3 dados.")', 1),
            "en.ts": ("a: 'Roll one die', b: (n: number) => `${n} dice`", 1),
            "en.double.ts": ("a: \"It isn't one die\", \"die\": 'Tea'", 1),
            "en.key.ts": ("{ 'die': 'Tea', \"die\": 'Tea' }", 0),
            "en.choice.ts": ("a: one ? 'Roll one die' : \"Roll a die\"", 2),
            "en.first.ts": ('a: one ? "Roll one die" : two', 1),
            "E.cs": ('T($"{Count(fallen, "model")} fall{(fallen == 1 ? "s" : "")}.", $"Caen: {fallen}.")', 0),
            "D.cs": ('T($"Roll {count} dice.", $"Tira {total} dados.")', 1),
            "es.ts": ("a: 'Tira un dado'", 0),
            "B.cs": ('T($"Moves {unit.Move}.", $"Mueve {unit.Wounds}.")', 1),
            "C.cs": ('T($"{Count(hits.Total, "hit")}.", $"{Count(hits.Total, "impacto")}.")', 0),
            "notes.json": ('{"abilities": {"Tea": "Roll one die."}, "id": "die"}', 1),
            "notes.es.json": ('{"abilities": {"Tea": "Hiere con 1 menos."}}', 1),
        }
        with tempfile.TemporaryDirectory() as folder:
            for name, (text, expected) in cases.items():
                with self.subTest(name=name):
                    path = Path(folder, name)
                    path.write_text(text, encoding="utf-8")
                    self.assertEqual(expected, len(list(check(path))))

    def test_a_spanish_file_is_read_as_spanish(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "es.ts")
            path.write_text("a: 'Tira un dado'", encoding="utf-8")
            self.assertEqual([(1, "es", "Tira un dado")], read(path)[0])

    def test_a_folder_gives_every_kind_of_text_file(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("A.cs", "i18n/en.ts", "i18n/es.ts", "army-notes.json", "battlefield.es.json", "node_modules/en.ts", "other.ts", "package.json"):
                path = Path(folder, name)
                path.parent.mkdir(exist_ok=True)
                path.write_text("{}")
            self.assertEqual(["A.cs", "army-notes.json", "battlefield.es.json", "en.ts", "es.ts"], sorted(f.name for f in files_in(Path(folder))))


if __name__ == "__main__":
    unittest.main()
