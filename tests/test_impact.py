import unittest
from app.queries import impact
from app.diff import unified_diff

SECTIONS = [
 {'num':'1','title':'Definitions','text':'"road authority" means the authority. "protected route" means a route.'},
 {'num':'2','title':'Permit','text':'A person needs a permit from the road authority on a protected route.'},
 {'num':'3','title':'Emergency','text':'Section 2 does not apply to emergency works.'},
 {'num':'4','title':'Inspection','text':'The authority may inspect under section 2.'},
]

class ImpactTests(unittest.TestCase):
 def test_direct_and_definition(self):
  out=impact(SECTIONS,'2',2)
  self.assertTrue(any(x['section']=='3' and x['distance']==1 for x in out))
  self.assertTrue(any(x['section']=='1' or x['section']=='4' for x in out))
 def test_no_cycles_or_duplicate_paths(self):
  s=SECTIONS+[{'num':'5','title':'Cycle','text':'Section 3 refers to section 2.'}]
  out=impact(s,'2',4)
  self.assertEqual(len({(x['section'],tuple(x['path'])) for x in out}),len(out))
 def test_diff(self):
  d=unified_diff('A permit is required.','A permit is required for works.')
  self.assertTrue(any(line.startswith('+') for line in d))
 def test_missing_reference_is_not_silently_created(self):
  s=[{'num':'1','title':'Missing','text':'See section 99 for details.'}]
  self.assertEqual(impact(s,'1',2),[])
 def test_multiple_acts_keep_overlapping_numbers_separate(self):
  first=[{'num':'1','title':'A','text':'Section 2 applies.'},{'num':'2','title':'A2','text':'A'}]
  second=[{'num':'1','title':'B','text':'Section 2 applies.'},{'num':'2','title':'B2','text':'B'}]
  self.assertEqual(impact(first,'2',2)[0]['title'],'A')
  self.assertEqual(impact(second,'2',2)[0]['title'],'B')

if __name__=='__main__': unittest.main()
