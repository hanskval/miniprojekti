import unittest
from unittest.mock import patch
import app as app_routes
from config import app
from db_helper import setup_db
from repositories import citations


BOOK = {
    "type": "book",
    "title": "Clean Code",
    "author": "Robert Martin",
    "year": "2008",
    "publisher": "Prentice Hall",
}

EVERY_TYPE = {
    "book": {"publisher": "P", "note": "N"},
    "article": {"journal": "J", "volume": "1", "issue": "2", "pages": "3-4", "month": "May"},
    "inproceedings": {"booktitle": "B", "editor": "E"},
    "conference": {"booktitle": "B", "editor": "E"},
    "proceedings": {"editor": "E"},
    "booklet": {"address": "Helsinki"},
    "inbook": {"publisher": "P", "pages": "1-2", "editor": "E"},
    "incollection": {"booktitle": "B", "publisher": "P", "editor": "E"},
    "manual": {"organization": "O"},
    "mastersthesis": {"school": "S", "address": "Helsinki"},
    "phdthesis": {"school": "S", "address": "Helsinki"},
    "techreport": {"institution": "I", "issue": "7"},
    "unpublished": {"note": "N", "month": "May"},
    "misc": {"publisher": "P"},
}


def citation_of_type(citation_type, title="T"):
    return {"type": citation_type, "title": title, "author": "A", "year": "2020",
            **EVERY_TYPE[citation_type]}


class DatabaseTestCase(unittest.TestCase):
    def setUp(self):
        self.context = app.app_context()
        self.context.push()
        setup_db()

    def tearDown(self):
        self.context.pop()


class TestCreateCitation(DatabaseTestCase):
    def test_database_is_empty_at_start(self):
        self.assertEqual(len(citations.get_citations()), 0)

    def test_created_book_is_saved(self):
        citations.create_citation(BOOK)
        saved = citations.get_citations()
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0].title, "Clean Code")
        self.assertEqual(saved[0].year, 2008)

    def test_optional_field_is_saved(self):
        citations.create_citation({**BOOK, "note": "Good book"})
        self.assertEqual(citations.get_citations()[0].note, "Good book")

    def test_type_is_case_insensitive(self):
        citations.create_citation({**BOOK, "type": " Book "})
        self.assertEqual(citations.get_citations()[0].type, "book")

    def test_invalid_type_raises_error(self):
        with self.assertRaises(ValueError):
            citations.create_citation({**BOOK, "type": "dvz"})

    def test_missing_required_field_raises_error(self):
        with self.assertRaisesRegex(ValueError, "title is required"):
            citations.create_citation({**BOOK, "title": "  "})

    def test_year_must_be_a_number(self):
        with self.assertRaisesRegex(ValueError, "year must be a number"):
            citations.create_citation({**BOOK, "year": "abc"})

    def test_field_of_another_type_raises_error(self):
        with self.assertRaisesRegex(ValueError, "do not match"):
            citations.create_citation({**BOOK, "journal": "A Journal"})

    def test_article_requires_journal(self):
        article = {"type": "article", "title": "T", "author": "A", "year": "2020",
                   "volume": "1", "issue": "2", "pages": "3-4"}
        with self.assertRaisesRegex(ValueError, "journal is required"):
            citations.create_citation(article)

    def test_techreport_requires_institution(self):
        report = {"type": "techreport", "title": "T", "author": "A", "year": "2020"}
        with self.assertRaisesRegex(ValueError, "institution is required"):
            citations.create_citation(report)

    def test_thesis_accepts_address(self):
        citations.create_citation({"type": "mastersthesis", "title": "T", "author": "A",
                                   "year": "2020", "school": "UH", "address": "Helsinki"})
        self.assertEqual(citations.get_citations()[0].address, "Helsinki")

    def test_misc_accepts_many_optional_fields(self):
        citations.create_citation({"type": "misc", "title": "T", "author": "A",
                                   "year": "2020", "publisher": "P", "journal": "J"})
        saved = citations.get_citations()[0]
        self.assertEqual(saved.publisher, "P")
        self.assertEqual(saved.journal, "J")

    def test_create_book_citation_helper(self):
        citations.create_book_citation("book", "Author", "Title", 2001, "Publisher")
        self.assertEqual(citations.get_citations()[0].author, "Author")


class TestReadUpdateRemoveCitation(DatabaseTestCase):
    def test_get_citations_by_type_filters(self):
        citations.create_citation(BOOK)
        citations.create_citation({"type": "misc", "title": "M", "author": "A", "year": "2020"})
        books = citations.get_citations_by_type("book")
        self.assertEqual(len(books), 1)
        self.assertEqual(books[0].title, "Clean Code")

    def test_get_citations_by_invalid_type_raises_error(self):
        with self.assertRaises(ValueError):
            citations.get_citations_by_type("dvz")

    def test_get_citation_returns_none_when_missing(self):
        self.assertIsNone(citations.get_citation(999))

    def test_update_changes_citation(self):
        citations.create_citation(BOOK)
        citation_id = citations.get_citations()[0].id
        citations.update_citation(citation_id, {**BOOK, "title": "Clean Code 2"})
        self.assertEqual(citations.get_citation(citation_id).title, "Clean Code 2")
        self.assertEqual(len(citations.get_citations()), 1)

    def test_update_clears_removed_optional_field(self):
        citations.create_citation({**BOOK, "note": "Old note"})
        citation_id = citations.get_citations()[0].id
        citations.update_citation(citation_id, BOOK)
        self.assertIsNone(citations.get_citation(citation_id).note)

    def test_update_missing_citation_raises_error(self):
        with self.assertRaisesRegex(ValueError, "not found"):
            citations.update_citation(999, BOOK)

    def test_update_with_invalid_data_raises_error(self):
        citations.create_citation(BOOK)
        citation_id = citations.get_citations()[0].id
        with self.assertRaisesRegex(ValueError, "year must be a number"):
            citations.update_citation(citation_id, {**BOOK, "year": "x"})

    def test_remove_deletes_citation(self):
        citations.create_citation(BOOK)
        citation_id = citations.get_citations()[0].id
        citations.remove_citation(citation_id)
        self.assertEqual(len(citations.get_citations()), 0)

    def test_column_names_include_common_fields(self):
        names = citations.get_column_names()
        for name in ("type", "title", "author", "year"):
            self.assertIn(name, names)


class TestEveryCitationType(DatabaseTestCase):
    def test_every_type_can_be_created(self):
        for citation_type in EVERY_TYPE:
            with self.subTest(citation_type=citation_type):
                citations.create_citation(citation_of_type(citation_type))
        self.assertEqual(len(citations.get_citations()), len(EVERY_TYPE))

    def test_every_type_can_be_updated(self):
        for citation_type in EVERY_TYPE:
            with self.subTest(citation_type=citation_type):
                citations.create_citation(citation_of_type(citation_type))
                citation_id = citations.get_citations()[-1].id
                citations.update_citation(citation_id, citation_of_type(citation_type, "New"))
                self.assertEqual(citations.get_citation(citation_id).title, "New")


class TestBibliography(DatabaseTestCase):
    def setUp(self):
        super().setUp()
        self.client = app_routes.app.test_client()

    def test_download_link_is_hidden_when_there_are_no_citations(self):
        response = self.client.get("/citation_list")

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b'id="download_all_citations_button"', response.data)

    def test_download_link_is_shown_when_a_citation_exists(self):
        citations.create_citation(BOOK)

        response = self.client.get("/citation_list")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="download_all_citations_button"', response.data)

    def test_preview_hides_download_link_when_there_are_no_citations(self):
        response = self.client.get("/preview_bibtex")

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b'id="download_bibtex_preview_button"', response.data)
        self.assertIn(b"No citations available to download.", response.data)

    def test_preview_contains_every_reference_and_download_link(self):
        citations.create_citation(BOOK)
        citations.create_citation({
            "type": "article",
            "title": "Testing & Quality",
            "author": "Maija Student",
            "year": "2026",
            "journal": "Journal of Tests",
            "volume": "1",
            "issue": "2",
            "pages": "3-4",
        })

        response = self.client.get("/preview_bibtex")
        content = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("2 references", content)
        self.assertIn("Clean Code", content)
        self.assertIn(r"Testing \&amp; Quality", content)
        self.assertIn('id="download_bibtex_preview_button"', content)
        self.assertNotIn("No citations available to download.", content)

    def test_download_all_still_returns_bibtex_attachment(self):
        citations.create_citation(BOOK)

        response = self.client.get("/make_bibtex")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "application/x-bibtex")
        self.assertIn(
            'attachment; filename="citations.bib"',
            response.headers["Content-Disposition"],
        )
        self.assertIn("title = {Clean Code}", response.get_data(as_text=True))


class TestUpdateErrors(DatabaseTestCase):
    def setUp(self):
        super().setUp()
        citations.create_citation(BOOK)
        self.citation_id = citations.get_citations()[0].id

    def test_update_with_invalid_type_raises_error(self):
        with self.assertRaises(ValueError):
            citations.update_citation(self.citation_id, {**BOOK, "type": "dvz"})

    def test_update_with_field_of_another_type_raises_error(self):
        with self.assertRaisesRegex(ValueError, "do not match"):
            citations.update_citation(self.citation_id, {**BOOK, "journal": "J"})

    def test_update_with_missing_required_field_raises_error(self):
        with self.assertRaisesRegex(ValueError, "author is required"):
            citations.update_citation(self.citation_id, {**BOOK, "author": ""})

    def test_failed_update_is_rolled_back(self):
        with patch.object(citations.db.session, "commit", side_effect=RuntimeError("db down")):
            with self.assertRaises(RuntimeError):
                citations.update_citation(self.citation_id, {**BOOK, "title": "New"})
        self.assertEqual(citations.get_citation(self.citation_id).title, "Clean Code")
