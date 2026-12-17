import unittest
from src.data import load_records, document, requested_years

class TestData(unittest.TestCase):
    def test_coverage(self):
        rows=load_records(); 
        self.assertEqual(len(rows),23); 
        self.assertEqual(len({r['year'] for r in rows}),23)
    
    def test_latest(self):
        row=load_records()[-1]; 
        self.assertEqual((row['year'],row['winner'],row['top_scorer_goals']),('2026','Spain','10')); 
        self.assertIn('Rodri',document(row))
    
    def test_years(self):
        self.assertEqual(requested_years('Compare 2022 and 2026'),{2022,2026})
    
    def test_awards(self):
        self.assertTrue(all(r['goalkeeper_award_status']=='Not officially awarded' for r in load_records() if int(r['year'])<1994))
