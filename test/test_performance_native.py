import unittest
import MassSpectraAnalysis.performance_native as pn

class TestNativeModule(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		pass

	def test_native_binding(self):
		result = pn.add(1, 2)
		self.assertEqual(result, 7)
