import unittest
from offline_review import review_python

class ReviewTests(unittest.TestCase):
    def test_syntax_error(self):
        findings = review_python("def f(:\n    pass")
        self.assertEqual(findings[0].category, "Syntax")

    def test_flag_patterns(self):
        source = "from math import *\ndef f(items=[]):\n    try:\n        return eval('1')\n    except:\n        return 0"
        self.assertEqual([f.category for f in review_python(source)], ["Readability", "Correctness", "Safety", "Error handling"])

    def test_valid_python(self):
        self.assertEqual(review_python("def add(a, b):\n    return a + b"), [])

    def test_never_executes_code(self):
        self.assertEqual(review_python("raise RuntimeError('should never be executed')"), [])
