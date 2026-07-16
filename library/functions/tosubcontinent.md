---
function: tosubcontinent
url: https://docs.cloud.google.com/data-studio/tosubcontinent
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# TOSUBCONTINENT Stay organized with collections Save and categorize content based on your preferences. 

Returns the subcontinent name for the specified geolocation. 

## Sample usage 

TOSUBCONTINENT(Subcontinent Code) 

## Syntax 

TOSUBCONTINENT( X [, input_format ]) 

### Parameters 

- X - a text field or expression, or a geo field or expression. 
- input_format - format for text field X . Optional if X is correctly configured as a geo field. 

## Input format 

TOSUBCONTINENT accepts the following input formats if X is a text field: 
- SUBCONTINENT_CODE 
- COUNTRY_ISO_CODE 
- REGION_ISO_CODE 

## Examples 

 | Example formula | Input | Output 
 | TOSUBCONTINENT(Subcontinent Code) | 143 | Central Asia 
 | TOSUBCONTINENT(Country Data, 'COUNTRY_ISO_CODE') | MX | Central America 

## Related resources 

- Calculated fields 
- Data Studio function list Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
