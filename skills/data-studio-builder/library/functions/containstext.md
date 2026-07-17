---
function: containstext
url: https://docs.cloud.google.com/data-studio/containstext
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# CONTAINS_TEXT Stay organized with collections Save and categorize content based on your preferences. 

Returns true if the specified text is found in the field or expression; otherwise, returns false . 

## Sample usage 

CONTAINS_TEXT(Campaign, "Sale") 

## Syntax 

CONTAINS_TEXT( X , text ) 

### Parameters 

- X - a field or expression of any type. 
- text - the text to find within X. text can be a field, expression, or literal value. text is case-sensitive. 

## Examples 

 | Example formula | Input | Output 
 | CONTAINS_TEXT(Campaign, "Sale") | Summer Sale | true 
 | CONTAINS_TEXT(Campaign, "discount") | Summer Sale | false 

## Related resource 

- Calculated fields Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
