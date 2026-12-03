*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Go To  ${RESET_URL}

*** Test Cases ***
After adding a master's thesis citation it is shown in the list
    Open Citation Form  Master's thesis citation
    Fill Text  css=#mastersthesis-author  Maija Opiskelija
    Fill Text  css=#mastersthesis-title   Citation Managers in Practice
    Fill Text  css=#mastersthesis-year    2025
    Fill Text  css=#mastersthesis-school  University of Helsinki
    Click  css=details[open] button
    Go To  ${DATA_URL}?type=mastersthesis
    Get Text  css=#citation_list  *=  Citation Managers in Practice
    Get Text  css=#citation_list  *=  University of Helsinki

After adding a technical report citation it is shown in the list
    Open Citation Form  Technical report citation
    Fill Text  css=#techreport-author       Tech Writer
    Fill Text  css=#techreport-title        A Technical Report
    Fill Text  css=#techreport-year         2024
    Fill Text  css=#techreport-institution  Aalto University
    Click  css=details[open] button
    Go To  ${DATA_URL}?type=techreport
    Get Text  css=#citation_list  *=  A Technical Report
    Get Text  css=#citation_list  *=  Aalto University

After adding a miscellaneous citation it is shown in the list
    Open Citation Form  Miscellaneous citation
    Fill Text  css=#misc-author  Someone
    Fill Text  css=#misc-title   A Web Page
    Fill Text  css=#misc-year    2023
    Click  css=details[open] button
    Go To  ${DATA_URL}?type=misc
    Get Text  css=#citation_list  *=  A Web Page

*** Keywords ***
Open Citation Form
    [Arguments]  ${form_name}
    Go To  ${HOME_URL}
    Click  id=new_citation_button
    Click  text=${form_name}
