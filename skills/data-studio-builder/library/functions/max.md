---
function: max
url: https://docs.cloud.google.com/data-studio/max
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# MAX Stay organized with collections Save and categorize content based on your preferences. 

Returns the maximum value from an expression. 

## Sample usage 

MAX(Users per day) 

## Syntax 

MAX( X ) 

### Parameters 

- X - a numeric, date, or text field or expression. 

### Notes 

- X cannot be an aggregated field or the result of an aggregation function. 

## Examples 

 | Example formula | Input | Output 
 | MAX(Users per day) | 
- 95 
- 100 
- 92 | 100 
 | MAX(End date) | 
- 2022-02-10 
- 2021-12-31 
- 2022-02-09 | 2022-02-10 
 | MAX(Name) | 
- Alex 
- Kalani 
- Yuri | Yuri 

## Related resources 

- Calculated fields Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
