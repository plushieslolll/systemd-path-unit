import json
import pathlib
import subprocess
import sys
import unittest

SCRIPT = pathlib.Path(__file__).with_name('systemd-path-unit.py')

class Cases(unittest.TestCase):
    def check(self, args, data, expected):
        result = subprocess.run([sys.executable, SCRIPT, *args], input=data,
                                capture_output=True, text=True)
        if expected is None:
            self.assertNotEqual(result.returncode, 0)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), expected)

    def test_regression(self):
        self.check(['/' + 'a'*249], '', 'a'*249 + '.mount')
        self.check(['/' + 'a'*250], '', None)
        self.check(['/' + '-'*63], '', None)

    def test_help(self):
        for flag in ("-h", "--help"):
            with self.subTest(flag=flag):
                result = subprocess.run(
                    [sys.executable, SCRIPT, flag], input="invalid input",
                    capture_output=True, text=True, timeout=5,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"Usage: python3 {SCRIPT.name}", result.stdout)
                self.assertIn("Example:", result.stdout)
                self.assertEqual(result.stderr, "")

    def test_input_boundaries(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, *[]], input='',
            capture_output=True, text=True, timeout=5,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)
        self.assertTrue(result.stderr.strip())
        self.assertEqual(result.stdout.strip(), '')
        result = subprocess.run(
            [sys.executable, SCRIPT, *['/ok', 'bad']], input='',
            capture_output=True, text=True, timeout=5,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)
        self.assertTrue(result.stderr.strip())
        self.assertEqual(result.stdout.strip(), '')
        self.check(['/ok', '/'], '', 'ok.mount\n-.mount')

    def test_json_lines(self):
        args = ['--jsonl', '/mnt/a-b', '/']
        result = subprocess.run(
            [sys.executable, SCRIPT, *args], input='',
            capture_output=True, text=True, timeout=5,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        expected = [{'path': '/mnt/a-b', 'unit': 'mnt-a\\x2db.mount'},
         {'path': '/', 'unit': '-.mount'}]
        self.assertEqual(rows, expected)

    def test_examples(self):
        self.check(['/'], '', '-.mount')
        self.check(['/a-b/c'], '', 'a\\x2db-c.mount')
        self.check(['/a/../b'], '', None)

if __name__ == '__main__':
    unittest.main()
