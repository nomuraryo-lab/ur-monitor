import unittest
from monitor import eligible

class PriceTests(unittest.TestCase):
    def test_boundaries(self):
        rooms = [{'total': 149999}, {'total': 150000}, {'total': 150001}]
        self.assertEqual(eligible(rooms), rooms[:2])

if __name__ == '__main__':
    unittest.main()
