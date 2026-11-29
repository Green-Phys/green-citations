import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import generate_citations


class CitationPolicyTests(unittest.TestCase):
    def test_all_catalog_entries_are_used(self):
        policy, papers = generate_citations.load()
        self.assertEqual(generate_citations.cited_keys(policy), set(papers))

    def test_unapproved_methods_are_not_mapped(self):
        policy, _ = generate_citations.load()
        for component in policy["components"].values():
            if component["method-mapping-status"] == "review-required":
                self.assertEqual(component["methods"], {})

    def test_dois_are_unique(self):
        _, papers = generate_citations.load()
        dois = [paper["doi"].lower() for paper in papers.values()]
        self.assertEqual(len(dois), len(set(dois)))


    def test_draft_notes_are_not_published(self):
        policy, papers = generate_citations.load()
        text = generate_citations.markdown(policy, papers)
        self.assertNotIn("review-required", text)
        self.assertNotIn("Policy status", text)
        if policy["policy-status"] != "approved":
            self.assertNotIn(policy["policy-note"], text)
        for component in policy["components"].values():
            note = component.get("method-mapping-note")
            if note and component["method-mapping-status"] != "approved":
                self.assertNotIn(note, text)


if __name__ == "__main__":
    unittest.main()

