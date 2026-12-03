*** Settings ***
Resource  resource.robot
Library   OperatingSystem
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Go To  ${RESET_URL}

*** Test Cases ***
Downloading all citations gives a BibTeX file with every citation
    Create Book Citation  Matti Meikäläinen  Ohjelmistotuotanto
    Create Book Citation  Maija Opiskelija   Testaus & Laatu
    Go To  ${DATA_URL}
    ${content}=  Download File  id=download_all_citations_button
    Should Contain  ${content}  @book{
    Should Contain  ${content}  title = {Ohjelmistotuotanto}
    Should Contain  ${content}  title = {Testaus \\& Laatu}
    Should Contain  ${content}  author = {Maija Opiskelija}

Downloading one citation gives a BibTeX file with only that citation
    Create Book Citation  Matti Meikäläinen  Ohjelmistotuotanto
    Create Book Citation  Maija Opiskelija   Toinen Kirja
    Go To  ${DATA_URL}
    ${content}=  Download File  css=#citation_list >> text=Toinen Kirja
    Should Contain  ${content}  title = {Toinen Kirja}
    Should Not Contain  ${content}  Ohjelmistotuotanto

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

Download File
    [Arguments]  ${selector}
    ${promise}=  Promise To Wait For Download  ${TEMPDIR}/downloaded.bib
    Click  ${selector}
    ${file}=  Wait For  ${promise}
    ${content}=  Get File  ${file}[saveAs]
    RETURN  ${content}
