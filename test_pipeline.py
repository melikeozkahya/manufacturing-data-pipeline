import unittest
from pipeline import generate, clean
class PipelineTests(unittest.TestCase):
    def test_reconciliation(self):
        raw=generate(); good,bad=clean(raw)
        self.assertEqual(len(raw),len(good)+len(bad))
        self.assertEqual(len(bad),60)
        self.assertTrue(good.event_id.is_unique)
        self.assertFalse(good.isna().any().any())
        self.assertTrue(good.pressure_bar.between(1,4).all())
if __name__=='__main__': unittest.main()
