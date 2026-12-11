*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
Searching by title shows only matching citations
    Create Book Citation  Matti Meikäläinen  Ohjelmistotuotanto
    Create Book Citation  Maija Opiskelija   Tietokantojen perusteet
    Go To  ${DATA_URL}
    Fill Text  id=citation-search  tietokantojen
    Click  css=form button[type=submit]
    Get Text  id=citation_list  contains  Tietokantojen perusteet
    Get Text  id=citation_list  not contains  Ohjelmistotuotanto

Searching by author shows only that author's citations
    Create Book Citation  Matti Meikäläinen  Ohjelmistotuotanto
    Create Book Citation  Maija Opiskelija   Tietokantojen perusteet
    Go To  ${DATA_URL}
    Fill Text  id=citation-search  Meikäläinen
    Select Options By  id=citation-search-column  value  author
    Click  css=form button[type=submit]
    Get Text  id=citation_list  contains  Ohjelmistotuotanto
    Get Text  id=citation_list  not contains  Tietokantojen perusteet

Clearing the search shows all citations again
    Create Book Citation  Matti Meikäläinen  Ohjelmistotuotanto
    Create Book Citation  Maija Opiskelija   Tietokantojen perusteet
    Go To  ${DATA_URL}?q=tietokantojen
    Click  text=Clear
    Get Text  id=citation_list  contains  Ohjelmistotuotanto
    Get Text  id=citation_list  contains  Tietokantojen perusteet

Preview page can be opened from the top bar
    Go To  ${HOME_URL}
    Click  id=preview_all_citations_button
    Get Text  h1  ==  Bibliography preview

Preview shows the BibTeX of every citation
    Create Book Citation  Matti Meikäläinen  Ohjelmistotuotanto
    Create Book Citation  Maija Opiskelija   Tietokantojen perusteet
    Click  id=preview_all_citations_button
    Get Text  body  contains  2 references
    Get Text  id=bibtex-preview  contains  @book{
    Get Text  id=bibtex-preview  contains  title = {Ohjelmistotuotanto}
    Get Text  id=bibtex-preview  contains  title = {Tietokantojen perusteet}

Preview without citations says there is nothing to download
    Go To  ${HOME_URL}
    Click  id=preview_all_citations_button
    Get Text  body  contains  No citations available to download.

*** Keywords ***
Create Book Citation
    [Arguments]  ${author}  ${title}
    Go To  ${HOME_URL}
    Click  id=new_citation_button
    Fill Text  css=#book-author     ${author}
    Fill Text  css=#book-title      ${title}
    Fill Text  css=#book-year       2026
    Fill Text  css=#book-publisher  Gaudeamus
    Click  css=details[open] button
