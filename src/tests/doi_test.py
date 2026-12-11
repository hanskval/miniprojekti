import unittest
from unittest.mock import Mock, patch

import app as app_routes
from config import app
from db_helper import setup_db
from repositories import citations


class TestDoiCitationImport(unittest.TestCase):
    def setUp(self):
        self.context = app.app_context()
        self.context.push()
        setup_db()
        app.config["TESTING"] = True
        app.secret_key = "test"
        self.client = app.test_client()

    def tearDown(self):
        self.context.pop()

    @patch.object(app_routes.requests, "get")
    def test_invalid_doi_does_not_call_doi_service(self, get):
        response = self.client.post(
            "/doi",
            data={"doi": "10.0000/invalid-doi"},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"The DOI you entered is not valid.", response.data)
        get.assert_not_called()

    @patch.object(app_routes.requests, "get")
    def test_doi_lookup_can_save_parsed_article(self, get):
        bibtex = (
            "@article{article1, title={A Paper}, "
            "author={Doe, Jane and Smith, John}, year={2024}, "
            "journal={A Journal}, volume={3}, number={2}, pages={1-9}}"
        )
        get.return_value = Mock(
            status_code=200,
            headers={"Content-Type": "application/x-bibtex"},
            text=bibtex,
            content=bibtex.encode(),
        )

        lookup_response = self.client.post(
            "/doi",
            data={"doi": "10.1145/example"},
        )

        self.assertEqual(lookup_response.status_code, 200)
        self.assertIn(b'name="issue"', lookup_response.data)
        self.assertIn(b'value="2"', lookup_response.data)
        self.assertIn(b'action="/doi/add"', lookup_response.data)

        save_response = self.client.post(
            "/doi/add",
            data={
                "doi": "10.1145/example",
                "type": "article",
                "title": "A Paper",
                "author": "Doe, Jane and Smith, John",
                "year": "2024",
                "journal": "A Journal",
                "volume": "3",
                "issue": "2",
                "pages": "1-9",
            },
        )

        self.assertEqual(save_response.status_code, 302)
        self.assertEqual(save_response.location, "/doi")
        saved = citations.get_citations()
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0].type, "article")
        self.assertEqual(saved[0].title, "A Paper")
        self.assertEqual(saved[0].issue, "2")
        self.assertEqual(saved[0].year, 2024)

    @patch.object(app_routes.requests, "get")
    def test_doi_lookup_without_parseable_entry_does_not_offer_save(self, get):
        get.return_value = Mock(
            status_code=200,
            headers={"Content-Type": "application/x-bibtex"},
            text="not a BibTeX entry",
            content=b"not a BibTeX entry",
        )

        response = self.client.post("/doi", data={"doi": "10.1145/example"})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Could not prepare the citation", response.data)
        self.assertNotIn(b'action="/doi/add"', response.data)
        self.assertEqual(citations.get_citations(), [])

    def test_inproceedings_bibtex_maps_booktitle(self):
        citation = app_routes._citation_from_bibtex(    # pylint: disable=protected-access
            "@inproceedings{paper, title={A Paper}, author={A Writer}, "
            "year={2024}, booktitle={Proceedings of ACM}}"
        )

        self.assertEqual(citation["type"], "inproceedings")
        self.assertEqual(citation["booktitle"], "Proceedings of ACM")
