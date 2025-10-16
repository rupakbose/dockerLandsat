import unittest
import numpy as np
from utils.convert8bit import convert_to_8bit

class TestConvert8Bit(unittest.TestCase):
    #convert8bit returns a 8bit dtype array the same size as input
    def test_dtype(self):

        rgb_array = np.random.randint(0, 10000, (100, 100, 3), dtype=np.uint16)
        rgb_8bit = convert_to_8bit(rgb_array)
        self.assertEqual(rgb_8bit.dtype, np.uint8)


    def test_value_range(self):
        rgb_array = np.random.randint(0, 10000, (100, 100, 3), dtype=np.uint16)
        rgb_8bit = convert_to_8bit(rgb_array)
        self.assertTrue(np.all(rgb_8bit >= 0) and np.all(rgb_8bit <= 255))


    def test_shape(self):
        rgb_array = np.random.randint(0, 10000, (100, 100, 3), dtype=np.uint16)
        rgb_8bit = convert_to_8bit(rgb_array)
        self.assertEqual(rgb_8bit.shape, rgb_array.shape)
