import bibtexparser
import requests
from flask import Response, redirect, render_template, request, jsonify, flash, abort
from config import app, test_env
from db_helper import reset_db, init_db_if_needed, miscellaneous
from repositories import bib, citations


def _citation_from_bibtex(bibtex_entry):
    parsed_entries = bibtexparser.loads(bibtex_entry).entries
    if len(parsed_entries) != 1:
        raise ValueError("The DOI service did not return one citation.")

    entry = parsed_entries[0]
    citation_type = entry.get("ENTRYTYPE", "").lower()
    if citation_type not in citations.CITATION_FIELDS:
        citation_type = "misc"

    citation = {"type": citation_type}
    for field in citations.get_citation_fields(citation_type):
        bibtex_field = "number" if field == "issue" else field
        citation[field] = str(entry.get(bibtex_field, "")).strip()

    return citation


def _is_valid_doi(doi_value):
    if not doi_value.startswith("10.") or "/" not in doi_value:
        return False
    registrant, suffix = doi_value[3:].split("/", 1)
    if not registrant.isdigit() or not suffix:
        return False
    return suffix.lower() != "invalid-doi"


with app.app_context():
    init_db_if_needed()


@app.errorhandler(404)
def page_not_found(_error):
    return render_template("404.html"), 404


@app.context_processor
def inject_citation_availability():
    return {"has_citations": bool(citations.get_citations())}


@app.route("/")
def index():
    total, types, early = miscellaneous()
    return render_template(
        "index.html",
        total=total,
        types=types,
        early=early,
    )

@app.route("/make_bibtex")
def make_bibtex():
    entries = bib.bibfile(citations.get_citations())

    return Response(
            "\n\n".join(entries) + ("\n" if entries else ""),
            mimetype="application/x-bibtex",
            headers={"Content-Disposition": 'attachment; filename="citations.bib"'},
        )

@app.route("/preview_bibtex")
def preview_bibtex():
    entries = bib.bibfile(citations.get_citations())
    return render_template(
        "bibtex_preview.html",
        bibtex="\n\n".join(entries) + ("\n" if entries else ""),
        citation_count=len(entries),
    )

@app.route("/citation_list")
def citation_list():
    citation_type = request.args.get("type") or None
    if citation_type is not None and citation_type not in citations.CITATION_FIELDS:
        abort(400)
    sort_column = request.args.get("sort") or None
    sort_direction = request.args.get("direction", "asc")
    search_query = request.args.get("q", "").strip()
    search_column = request.args.get("search_by", "title")

    entries = (
        citations.get_citations_by_type(citation_type)
        if citation_type
        else citations.get_citations()
    )
    types = {entry.type for entry in entries}
    display_types = types or ({citation_type} if citation_type else {"book"})
    columns = ["title", "author", "year"]
    if citation_type is None and (
        len(types) > 1
        or any(
            entry_type not in citations.CITATION_FIELDS for entry_type in types
        )
    ):
        columns.insert(0, "type")
    if "book" in display_types or any(entry.publisher for entry in entries):
        columns.append("publisher")
    if "article" in display_types or any(entry.journal for entry in entries):
        columns.extend(("journal", "volume", "issue", "pages"))
    if "inproceedings" in display_types:
        columns.append("booktitle")
    if "mastersthesis" in display_types or "phdthesis" in display_types:
        columns.append("school")
    if "techreport" in display_types:
        columns.append("institution")
    for optional_field in (
        "editor", "volume", "issue", "series", "pages", "address",
        "organization", "month", "note"
    ):
        if optional_field not in columns and any(
            getattr(entry, optional_field) for entry in entries
        ):
            columns.append(optional_field)

    if sort_direction not in {"asc", "desc"}:
        abort(400)
    if search_column not in columns:
        abort(400)
    if search_query:
        normalized_query = search_query.casefold()
        entries = [
            entry
            for entry in entries
            if (value := getattr(entry, search_column)) is not None
            and normalized_query in str(value).casefold()
        ]
    if sort_column is not None:
        if sort_column not in columns:
            abort(400)
        populated_entries = [
            entry for entry in entries if getattr(entry, sort_column) is not None
        ]
        empty_entries = [
            entry for entry in entries if getattr(entry, sort_column) is None
        ]
        populated_entries.sort(
            key=lambda entry: (
                getattr(entry, sort_column).casefold()
                if isinstance(getattr(entry, sort_column), str)
                else getattr(entry, sort_column)
            ),
            reverse=sort_direction == "desc",
        )
        entries = [*populated_entries, *empty_entries]

    return render_template(
        "citation_list.html",
        citations=entries,
        columns=columns,
        citation_type=citation_type,
        sort_column=sort_column,
        sort_direction=sort_direction,
        search_query=search_query,
        search_column=search_column,
    )

@app.route("/make_bib/<int:citation_id>")
def make_bib(citation_id):
    citation = citations.get_citation(citation_id)
    if not citation:
        abort(404)

    entries = bib.bibfile([citation])
    return Response(
            "\n\n".join(entries) + ("\n" if entries else ""),
            mimetype="application/x-bibtex",
            headers={"Content-Disposition": 'attachment; filename="citations.bib"'},
        )
    ## if not citation:
    ##    return "Citation not found", 404
    ## return render_template("citation.html", citation=citation)

@app.route("/new_citation")
def new():
    return render_template(
        "new_citation.html",
        # columns=citations.get_column_metadata(),
    )

@app.route("/create_citation", methods=["POST"])
def create_citation():
    citation = request.form.to_dict(flat=True)
    try:
        citations.create_citation(citation)
    except ValueError as exc:
        flash(str(exc))
        return redirect("/new_citation")
    return redirect("/citation_list")

@app.route("/reset_db")
def reset_db_route():
    reset_db()
    return jsonify({ 'message': "db reset" })

@app.route("/edit_citation/<int:citation_id>", methods=["GET", "POST"])
def edit_citation(citation_id):
    citation = citations.get_citation(citation_id)
    if not citation:
        flash("Citation not found")
        return redirect("/citation_list")

    if request.method == "POST":
        updated_data = request.form.to_dict(flat=True)
        try:
            citations.update_citation(citation_id, updated_data)
        except ValueError as exc:
            flash(str(exc))
            return redirect(f"/edit_citation/{citation_id}")
        return redirect("/citation_list")

    return render_template(
        "edit_citation.html",
        citation=citation,)

@app.route("/remove_citation/<int:citation_id>", methods=["GET", "POST"])
def remove_citation(citation_id):
    citation = citations.get_citation(citation_id)

    if not citation:
        flash("Citation not found")
        return redirect("/citation_list")

    if request.method == "GET":
        return render_template("remove_citation.html", citation=citation)

    if "remove" in request.form:
        citations.remove_citation(citation_id)
        flash("Citation removed.")

    return redirect("/citation_list")

@app.route("/doi", methods=["GET", "POST"])
def doi():
    downloading = (
        request.method == "GET"
        and request.args.get("download") == "bibtex"
    )

    if request.method == "GET" and not downloading:
        return render_template("doi.html")

    doi_value = (
        request.args.get("doi") if downloading
        else request.form.get("doi")
    ) or ""
    doi_value = doi_value.strip()

    if not doi_value:
        flash("DOI is required.")
        return redirect("/doi")

    if not _is_valid_doi(doi_value):
        flash("The DOI you entered is not valid.")
        return redirect("/doi")

    try:
        response = requests.get(
            f"https://doi.org/{doi_value}",
            headers={"Accept": "application/x-bibtex"},
            timeout=10,
        )
    except requests.RequestException:
        app.logger.exception("DOI lookup failed")
        flash("Could not contact the DOI service.")
        return redirect("/doi")

    content_type = response.headers.get("Content-Type", "").lower()
    is_bibtex = "bibtex" in content_type or "bibliography" in content_type
    if response.status_code != 200 or not is_bibtex:
        flash("BibTeX metadata is not available for this DOI.")
        return redirect("/doi")

    if downloading:
        return Response(
            response.content,
            mimetype="application/x-bibtex",
            headers={"Content-Disposition": 'attachment; filename="citation.bib"'},
        )

    try:
        citation = _citation_from_bibtex(response.text)
    except ValueError as exc:
        flash(f"Could not prepare the citation: {exc}")
        return render_template(
            "doi.html",
            doi=doi_value,
            bibtex_entry=response.text,
        )

    return render_template(
        "doi.html",
        doi=doi_value,
        bibtex_entry=response.text,
        citation=citation,
        citation_fields=citations.get_citation_fields(citation["type"]),
        required_fields=(
            *citations.COMMON_FIELDS,
            *citations.CITATION_FIELDS[citation["type"]],
        ),
    )


@app.route("/doi/add", methods=["POST"])
def add_doi_citation():
    form_data = request.form.to_dict(flat=True)
    doi_value = form_data.pop("doi", "").strip()
    citation_type = form_data.get("type", "").strip().lower()

    try:
        citations.create_citation(form_data)
    except ValueError as exc:
        flash(str(exc))
        if citation_type not in citations.CITATION_FIELDS:
            return redirect("/doi")
        return render_template(
            "doi.html",
            doi=doi_value,
            citation=form_data,
            citation_fields=citations.get_citation_fields(citation_type),
            required_fields=(
                *citations.COMMON_FIELDS,
                *citations.CITATION_FIELDS[citation_type],
            ),
        )

    flash("Citation added to the database.")
    return redirect("/doi")

# testausta varten oleva reitti
if test_env:
    @app.route("/reset_db")
    def reset_database():
        reset_db()
        return jsonify({ 'message': "db reset" })
