# Repository overview

This is a Python/Flask citation library application. Flask routes and Jinja templates provide the web UI, SQLAlchemy executes SQLite operations, and citations can be exported to BibTeX or added through DOI metadata lookup.

## Architecture

- `src/index.py` starts the development server on port 5001.
- `src/app.py` contains the Flask app routes, DOI/BibTeX request handling, flash messages, and template rendering.
- `src/config.py` creates the Flask and SQLAlchemy objects from environment variables loaded with `python-dotenv`.
- `src/repositories/citations.py` is the data/validation layer for citation types, required fields, optional fields, CRUD operations, sorting/filter helpers, and SQL queries.
- `src/repositories/bib.py` converts database rows into escaped BibTeX entries.
- `src/db_helper.py` initializes, resets, and migrates the SQLite schema.
- `src/schema.sql` is the source schema for database creation and migration.
- `src/templates/` contains Jinja HTML views; `src/static/style/main.css` contains the shared CSS.
- `src/tests/` contains pytest-discoverable unittest/Flask test modules (`*_test.py`).
- `src/story_tests/` contains Robot Framework Browser acceptance tests. `resource.robot` holds shared variables and browser setup.

The app imports `from config import ...` and `from repositories import ...` as repository-root modules. Run Python entry points through `uv` with the repository root as the working directory, so these imports resolve as in CI.

## Setup and environment

Python 3.12+ is declared by `pyproject.toml`. Use `uv` for all repository commands:

```bash
uv sync
```

Database and server environment variables are used by `src/config.py`. For local story-test runs, the test runner script supplies them itself. Common variables are:

- `DATABASE_URL`
- `TEST_ENV=true`
- `SECRET_KEY`

Initialize or reset the local SQLite database with:

```bash
DATABASE_URL=sqlite:///test.db SECRET_KEY=changeme uv run python src/db_helper.py
```

Start the web app:

```bash
DATABASE_URL=sqlite:///test.db SECRET_KEY=changeme TEST_ENV=true uv run python src/index.py
```

The app listens on `0.0.0.0:5001`.

## Build, test, and lint

CI uses Python 3.12 and performs these checks:

```bash
# Unit tests, matching the CI coverage scope
uv run pytest --cov=src/repositories --cov-report=xml src/tests

# Run one unit test class or method
uv run pytest src/tests/citations_test.py::TestCreateCitation
uv run pytest src/tests/citations_test.py::TestCreateCitation::test_created_book_is_saved

# Browser setup
uv run rfbrowser install --with-deps chromium

# Full Browser/Robot acceptance suite
bash run_robot_tests.sh

# Static lint
uv run pylint src
```

`run_robot_tests.sh` initializes the database, starts `src/index.py` in the background, waits for port 5001, runs Robot tests headlessly from `src/story_tests`, and stops the server.

There is no separate build step.

For a single Robot test after the database and server are running, use a Robot test name with `--test`:

```bash
uv run robot --variable HEADLESS:true --test "DOI page can be opened from the top bar" src/story_tests
```

Use the suite directory with direct Robot runs so suite setup and the project test tree are preserved. Do not pass a single `.robot` file when suite setup must apply.

Robot test failures and a running server are handled in `run_robot_tests.sh`; use that script for the normal full suite rather than manually starting each component.

## Code conventions

- Citation type metadata is centralized in `src/repositories/citations.py`: add or change fields through `CITATION_FIELDS`, `COMMON_FIELDS`, and the type-specific optional-field helpers.
- `create_citation` and `update_citation` validate citation types and required fields before SQL. Preserve that validation; do not accept arbitrary extra fields.
- SQL statements use SQLAlchemy `text(...)` and named parameters. Quote dynamic column names because only repository-defined field names should reach SQL.
- DOI handling in `src/app.py` requests BibTeX with `Accept: application/x-bibtex`, requires a successful DOI response, and accepts only metadata that parses into one citation.
- Database changes that must work with existing SQLite databases belong in `src/db_helper.py` migration logic as well as `src/schema.sql`.
- Unit tests run against the in-memory SQLite database configured by `src/tests/conftest.py`; `setup_db()` is used for a fresh schema in test setup.
- Robot tests reset application state through `/reset_db` and share browser/server variables from `src/story_tests/resource.robot`.
- Preserve the existing dynamic form behavior: allowed fields are type-specific, and the route/template data is derived from `get_citation_fields(...)`.
