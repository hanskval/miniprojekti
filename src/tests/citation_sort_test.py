import unittest

from app import app as flask_app
from db_helper import setup_db
from repositories import citations


class CitationSortTest(unittest.TestCase):
    def setUp(self):
        self.context = flask_app.app_context()
        self.context.push()
        setup_db()
        self.client = flask_app.test_client()
        citations.create_citation({
            "type": "book",
            "title": "Zulu",
            "author": "Writer",
            "year": "2022",
            "publisher": "Press",
        })
        citations.create_citation({
            "type": "book",
            "title": "alpha",
            "author": "Writer",
            "year": "2024",
            "publisher": "Press",
        })

    def tearDown(self):
        self.context.pop()

    def test_title_header_sorts_both_directions_and_toggles(self):
        ascending = self.client.get("/citation_list?sort=title&direction=asc")
        self.assertLess(
            ascending.data.index(b">alpha</a>"),
            ascending.data.index(b">Zulu</a>"),
        )
        self.assertIn(b"aria-sort=\"ascending\"", ascending.data)
        self.assertIn(b"sort=title&amp;direction=desc", ascending.data)

        descending = self.client.get("/citation_list?sort=title&direction=desc")
        self.assertLess(
            descending.data.index(b">Zulu</a>"),
            descending.data.index(b">alpha</a>"),
        )
        self.assertIn(b"aria-sort=\"descending\"", descending.data)
        self.assertIn(b"sort=title&amp;direction=asc", descending.data)

    def test_sort_links_preserve_type_filter(self):
        response = self.client.get(
            "/citation_list?type=book&sort=title&direction=asc"
        )

        self.assertIn(
            b"type=book&amp;sort=title&amp;direction=desc",
            response.data,
        )

    def test_search_filters_the_selected_column_case_insensitively(self):
        response = self.client.get(
            "/citation_list?search_by=title&q=ALP"
        )

        self.assertIn(b">alpha</a>", response.data)
        self.assertNotIn(b">Zulu</a>", response.data)
        self.assertIn(b'<option value="title" selected>', response.data)

    def test_search_and_sort_combine_and_keep_search_in_sort_links(self):
        response = self.client.get(
            "/citation_list?type=book&q=writer&search_by=author"
            "&sort=title&direction=asc"
        )

        self.assertLess(
            response.data.index(b">alpha</a>"),
            response.data.index(b">Zulu</a>"),
        )
        self.assertIn(b"q=writer", response.data)
        self.assertIn(b"search_by=author", response.data)

    def test_invalid_sort_column_or_direction_is_rejected(self):
        self.assertEqual(self.client.get("/citation_list?sort=id").status_code, 400)
        self.assertEqual(
            self.client.get("/citation_list?sort=title&direction=sideways").status_code,
            400,
        )
        self.assertEqual(
            self.client.get("/citation_list?search_by=id").status_code,
            400,
        )
