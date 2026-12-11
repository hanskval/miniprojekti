*** Settings ***
Resource  resource.robot
Suite Setup      Open Browser With Long Timeout
Suite Teardown   Close Browser

*** Test Cases ***
DOI page can be opened from the top bar
    Go To  ${HOME_URL}
    Click  text=Find by DOI
    Get Text  h2  ==  Find citation with DOI

Searching with a valid DOI shows a download link
    Go To  ${HOME_URL}/doi
    Fill Text  id=doi  10.1038/nature14539
    Click  css=form button
    Get Text  body  *=  BibTeX
    Get Element Count  text=Download entry  ==  1

Searching with an unknown DOI shows an error
    Go To  ${HOME_URL}/doi
    Fill Text  id=doi  10.0000/does-not-exist
    Click  css=form button
    Get Text  body  *=  BibTeX metadata is not available for this DOI.

Searching with an invalid DOI shows an error
    Go To  ${HOME_URL}/doi
    Fill Text  id=doi  10.0000/invalid-doi
    Click  css=form button
    Get Text  body  *=  The DOI you entered is not valid.

The DOI citation can be added directly to the citation list
    Go To  ${HOME_URL}/doi
    Fill Text  id=doi  10.1038/nature14539
    Click  css=form button
    Click  text=Add citation
    Go To  ${DATA_URL}
    Get Text  body  *=  Nature
    Get Text  body  *=  2015

*** Keywords ***
Open Browser With Long Timeout
    Open And Configure Browser
    Set Browser Timeout  60s
