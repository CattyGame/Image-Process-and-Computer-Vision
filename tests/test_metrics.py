import unittest
from src.metrics import compute_cer, edit_distance

class TestCER(unittest.TestCase):
    def test_cases(self):
        for pred, gt, expected in [('ABC','ABC',0), ('AABC','ABC',1),
                                   ('AB','ABC',1), ('AXC','ABC',1), ('','ABC',3),
                                   ('A30F70924','30F70924',1), ('ABCDE','A',4)]:
            with self.subTest(pred=pred, gt=gt):
                self.assertEqual(edit_distance(pred, gt), expected)
                self.assertAlmostEqual(compute_cer(pred, gt), expected / len(gt))
    def test_empty_label(self):
        with self.assertRaises(ValueError):
            compute_cer('ABC', '')
