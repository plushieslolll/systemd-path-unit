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

    def test_examples(self):
        self.check(['/'], '', '-.mount')
        self.check(['/a-b/c'], '', 'a\\x2db-c.mount')
        self.check(['/a/../b'], '', None)

if __name__ == '__main__':
    unittest.main()
