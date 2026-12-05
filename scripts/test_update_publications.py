import unittest
from update_publications import extract, query
class Tests(unittest.TestCase):
    def test_rows(self):
        base=dict(publication='https://dblp.org/rec/conf/test/X26',title='A & B',year='2026',venue='Test',doi='https://doi.org/10.1/test',kind='inproceedings')
        rows=[dict(base,ordinal='2',author='Second'),dict(base,ordinal='1',author='First'),dict(base,ordinal='1',author='First')]
        payload={'results':{'bindings':[{k:{'value':v} for k,v in row.items()} for row in rows]}}
        result=extract(payload,'47/7939')
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]['authors'],['First','Second'])
        self.assertEqual(result[0]['year'],2026)
    def test_empty(self):
        with self.assertRaises(ValueError): extract({'results':{'bindings':[]}},'47/7939')
    def test_query(self):
        self.assertIn('<https://dblp.org/pid/47/7939>',query('47/7939'))
if __name__=='__main__': unittest.main()
