---
function: concat
url: https://docs.cloud.google.com/data-studio/concat
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# CONCAT Stay organized with collections Save and categorize content based on your preferences. 

Returns text that is the concatenation of two or more fields or expressions. 

## Sample usage 

CONCAT(Campaign, ", ", Campaign Code) 

## Syntax 

CONCAT( X , Y [, Z ,...]) 

### Parameters 

- X - literal text, a field, or an expression containing at least one field. 
- Y - literal text, a field,or an expression containing at least one field. 
- Z - literal text, a field, or an expression containing at least one field. 

### Notes 

- Aggregated fields cannot be used as parameters. 

## Examples 

In the following examples, note that you can use either single quotes or double quotes, but they must be used consistently. 
 | Example formula | Output 
 | CONCAT(Campaign, ", ", Campaign Code) | Summer Sale, SS01 
 | CONCAT('Browser: ', Browser, ' OS Version: ', OS version) | Browser: Edge Version: 85.0.564.44 

## Related resources 

- Calculated fields 
- Data Studio function list Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
