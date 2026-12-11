*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Variables ***
@{PAGES}  /  /citation_list  /new_citation  /doi  /preview_bibtex

*** Test Cases ***
Every page has the same navigation bar
    FOR  ${page}  IN  @{PAGES}
        Go To  ${HOME_URL}${page}
        Get Element Count  css=nav.topbar  ==  1
        Get Element Count  css=nav.topbar a[href="/"]  ==  1
        Get Element Count  css=nav.topbar a[href="/citation_list"]  ==  1
        Get Element Count  css=nav.topbar a[href="/new_citation"]  ==  1
        Get Element Count  css=nav.topbar a[href="/doi"]  ==  1
        Get Element Count  css=nav.topbar a[href="/preview_bibtex"]  ==  1
    END

Every page uses the same stylesheet and font
    Go To  ${HOME_URL}
    ${font}=  Get Style  css=body  font-family
    FOR  ${page}  IN  @{PAGES}
        Go To  ${HOME_URL}${page}
        Get Element Count  css=link[href$="style/main.css"]  ==  1
        Get Style  css=body  font-family  ==  ${font}
    END

Navigation buttons are visible on every page
    FOR  ${page}  IN  @{PAGES}
        Go To  ${HOME_URL}${page}
        Get Element States  id=home_button  contains  visible
        Get Element States  id=new_citation_button  contains  visible
        Get Element States  id=preview_all_citations_button  contains  visible
    END

Navigation bar takes the user to the right pages
    Go To  ${HOME_URL}
    Click  css=nav.topbar a[href="/citation_list"]
    Get Url  ==  ${DATA_URL}
    Click  id=new_citation_button
    Get Text  h2  ==  Create a new citation
    Click  css=nav.topbar a[href="/doi"]
    Get Text  h2  ==  Find citation with DOI
    Click  id=home_button
    Get Text  h2  ==  Citation app

Citation list is shown as a table with readable headers
    Create Book Citation
    Go To  ${DATA_URL}
    Get Text  css=#citation_list th >> nth=0  contains  Title
    Get Text  css=#citation_list th >> nth=1  contains  Author
    Get Text  css=#citation_list  contains  Slaughterhouse-Five
    Get Text  css=#citation_list  contains  Kurt Vonnegut

*** Keywords ***
Create Book Citation
    Go To  ${HOME_URL}
    Click  id=new_citation_button
    Fill Text  css=#book-author     Kurt Vonnegut
    Fill Text  css=#book-title      Slaughterhouse-Five
    Fill Text  css=#book-year       1969
    Fill Text  css=#book-publisher  Delacorte
    Click  css=details[open] button
