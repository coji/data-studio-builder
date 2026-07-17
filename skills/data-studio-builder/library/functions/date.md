---
function: date
url: https://docs.cloud.google.com/data-studio/date
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback Stay organized with collections Save and categorize content based on your preferences. 

# DATE 

Creates a date. 

## Sample usage 

DATE(Year, Month, Day) 
DATE(Order Date and Time) 

## Syntax 

- Create a Date from Numbers. 
DATE( year , month , day ) 
- Create a Date from a Date & Time. 
DATE( datetime_expression ) 

### Parameters 

- year - a Number field or expression representing the year. 
- month - a Number field or expression representing the month. 
- day - a Number field or expression representing the day. 
- datetime_expression - a Date & Time field or expression. 

## Return data type 

Date 

## Examples 

 | Example formula | Output 
 | DATE(2020, 1, 10) | 2020-01-10 
 | DATE(DATETIME "2020-1-10 23:59:59") | 2020-01-10 

## Notes 

This function is not available for compatibility mode date types. 

## Related resources 

- Dates and times 
- Calculated fields 
- Data Studio function list Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
