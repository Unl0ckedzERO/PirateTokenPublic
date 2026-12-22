import unittest
from decision import choose, score, WEIGHTS

class PolicyTest(unittest.TestCase):
    def test_missing(self):
        self.assertIsNone(score({'breadth':2},{'breadth':[1]})[1])
    def test_ties(self):
        self.assertEqual(score(dict.fromkeys(WEIGHTS,1),dict.fromkeys(WEIGHTS,[1]))[1],50)
    def test_future(self):
        rows=[dict(date='2025-11-01',unique_core=1,weighted_count=10)]*60
        rows+=[dict(date='2025-11-28',unique_core=1,weighted_count=11)]
        self.assertEqual(choose(rows,2025),'2025-11-28')
        self.assertEqual(choose(rows+[dict(date='2025-12-01',weighted_count=1000)],2025),'2025-11-28')
    def test_deadline(self):
        self.assertEqual(choose([],2026),'2026-12-05')
