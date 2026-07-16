---
function: righttext
url: https://docs.cloud.google.com/data-studio/righttext
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# RIGHT_TEXT Stay organized with collections Save and categorize content based on your preferences. 

Returns a number of characters from the end of a specified string. 

## Sample usage 

RIGHT_TEXT(Campaign, 4) 

## Syntax 

RIGHT_TEXT( X , length ) 

### Parameters 

- X - a field or an expression of any type. 
- length - The number of characters to include in the substring. length can be a field, an expression, or a literal value. 

## Examples 

 | Example formula | Input | Output 
 | RIGHT_TEXT(Campaign, 4) | Summer Sale | Sale 
 | RIGHT_TEXT(Campaign, 5) | Summer Discount | count 

## Related resources 

- Calculated fields 
- Data Studio function list Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
