---
function: datediff
url: https://docs.cloud.google.com/data-studio/datediff
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback Stay organized with collections Save and categorize content based on your preferences. 

# DATE_DIFF 

Calculates the number of days between two compatibility mode dates. Important: This function supports only compatibility mode dates. We recommend upgrading any older date fields in your data sources to the new Date or Date & Time types and using the DATETIME_DIFF function instead. Learn more . 

## Sample usage 

DATE_DIFF(End Date, Start Date) 

## Syntax 

DATE_DIFF( X , Y ) 

### Parameters 

- X - a date field or date expression. 
- Y - a date field or date expression. 

## Notes 

DATE_DIFF calculates X - Y . If X > Y , the result is positive, otherwise the result is negative. 

## Examples 

 | Example formula | Input | Output 
 | DATE_DIFF(End Date, Start Date) | 
- End Date : Sep 28 2019 
- Start Date : Sep 10 2019 | 18 
 | DATE_DIFF(End Date, Start Date) | 
- End Date : Sep 9 2019 
- Start Date : Sep 10 2019 | -1 

## Related resources 

- Dates and times 
- Calculated fields 
- Data Studio function list Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
