*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Add Citations Of Three Types

*** Test Cases ***
Citation list shows a type column when there are several types
    Go To  ${DATA_URL}
    Get Text  css=#citation_list tr:first-child th:nth-child(1)  contains  Type

Clicking the type header sorts citations by type in ascending order
    Go To  ${DATA_URL}
    Sort By Type
    Wait For Elements State  css=th[aria-sort=ascending]  visible
    First Row Type Should Be  article
    Last Row Type Should Be   mastersthesis

Clicking the type header again sorts citations in descending order
    Go To  ${DATA_URL}
    Sort By Type
    Wait For Elements State  css=th[aria-sort=ascending]  visible
    Sort By Type
    Wait For Elements State  css=th[aria-sort=descending]  visible
    First Row Type Should Be  mastersthesis
    Last Row Type Should Be   article

*** Keywords ***
Sort By Type
    Click  css=#citation_list th a >> text=Type

Add Citations Of Three Types
    Reset Database
    Add Book Citation
    Add Master's Thesis Citation
    Add Article Citation

First Row Type Should Be
    [Arguments]  ${type}
    Get Text  css=#citation_list tr:nth-child(2) td:nth-child(1)  ==  ${type}

Last Row Type Should Be
    [Arguments]  ${type}
    Get Text  css=#citation_list tr:last-child td:nth-child(1)  ==  ${type}

Add Book Citation
    Go To  ${HOME_URL}
    Click  id=new_citation_button
    Fill Text  css=#book-author     Kurt Vonnegut
    Fill Text  css=#book-title      Slaughterhouse-Five
    Fill Text  css=#book-year       1969
    Fill Text  css=#book-publisher  Delacorte
    Click  css=details[open] button

Add Master's Thesis Citation
    Go To  ${HOME_URL}
    Click  id=new_citation_button
    Click  text=Master's thesis citation
    Fill Text  css=#mastersthesis-author  Maija Opiskelija
    Fill Text  css=#mastersthesis-title   Citation Managers in Practice
    Fill Text  css=#mastersthesis-year    2025
    Fill Text  css=#mastersthesis-school  University of Helsinki
    Click  css=details[open] button

Add Article Citation
    Go To  ${HOME_URL}
    Click  id=new_citation_button
    Click  text=Article citation
    Fill Text  css=#article-author   Yann LeCun
    Fill Text  css=#article-title    Deep learning
    Fill Text  css=#article-year     2015
    Fill Text  css=#article-journal  Nature
    Fill Text  css=#article-volume   521
    Fill Text  css=#article-issue    7553
    Fill Text  css=#article-pages    436-444
    Click  css=details[open] button
