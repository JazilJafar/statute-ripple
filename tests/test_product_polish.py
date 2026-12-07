import unittest
from app.reports import impact_report
from app.ui import PAGE

class ProductPolishTests(unittest.TestCase):
    def test_ui_exposes_backend_evidence_and_workflow(self):
        for marker in ['Active backend', 'Evidence inspector', 'Direct connections', 'Indirect dependency paths', 'Shared definitions', 'Export impact report', 'human verification']:
            self.assertIn(marker, PAGE)

    def test_report_contains_proposed_text_and_disclaimer(self):
        result={'section':{'num':'3','title':'Emergency works','dataset':'fictional-demo','source_url':'https://example.invalid','text':'Old'},'proposed_text':'New','diff':['- Old','+ New'],'results':[]}
        report=impact_report(result)
        self.assertIn('Proposed text', report)
        self.assertIn('New', report)
        self.assertIn('human legal review required', report)

if __name__ == '__main__': unittest.main()
