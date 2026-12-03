*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Go To  ${RESET_URL}

*** Test Cases ***
Remove asks for confirmation before deleting
    Create Book Citation
    Go To  ${DATA_URL}
    Click  text=Remove
    Get Text  h1  ==  Delete citation?
    Get Text  body  *=  Ohjelmistotuotanto

After deleting a citation it is no longer shown
    Create Book Citation
    Go To  ${DATA_URL}
    Click  text=Remove
    Click  css=button[name=remove]
    Get Text  body  *=  Citation removed.
    Get Text  css=#citation_list  not contains  Ohjelmistotuotanto
    ${rows}=  Get Element Count  css=#citation_list tr
    Should Be Equal As Integers  ${rows}  1

Cancelling delete keeps the citation
    Create Book Citation
    Go To  ${DATA_URL}
    Click  text=Remove
    Click  text=Cancel
    Get Text  css=#citation_list  *=  Ohjelmistotuotanto

*** Keywords ***
Create Book Citation
    Go To  ${HOME_URL}
    Click  id=new_citation_button
    Fill Text  css=#book-author     Matti Meikäläinen
    Fill Text  css=#book-title      Ohjelmistotuotanto
    Fill Text  css=#book-year       2026
    Fill Text  css=#book-publisher  Gaudeamus
    Click  css=details[open] button
