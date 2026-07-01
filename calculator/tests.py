import unittest

class TestCalculator(unittest.TestCase):
    # اختبارات الجمع
    def test_addition(self):
        self.assertEqual(1 + 1, 2)
    
    def test_addition_negative(self):
        self.assertEqual(-1 + -1, -2)
    
    def test_addition_zero(self):
        self.assertEqual(0 + 5, 5)
    
    # اختبارات الطرح
    def test_subtraction(self):
        self.assertEqual(5 - 3, 2)
    
    def test_subtraction_negative(self):
        self.assertEqual(-5 - -3, -2)
    
    # اختبارات الضرب
    def test_multiplication(self):
        self.assertEqual(3 * 4, 12)
    
    def test_multiplication_zero(self):
        self.assertEqual(5 * 0, 0)
    
    # اختبارات القسمة
    def test_division(self):
        self.assertEqual(10 / 2, 5)
    
    def test_division_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            result = 10 / 0

if __name__ == '__main__':
    unittest.main()
