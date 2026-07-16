---
function: percentile
url: https://docs.cloud.google.com/data-studio/percentile
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# PERCENTILE Stay organized with collections Save and categorize content based on your preferences. 

Returns the N th percentile of all values of X . N is a floating point value between 0 and 100. 

## Sample usage 

PERCENTILE(Users per day, 50) 

## Syntax 

PERCENTILE( X , N ) 

### Parameters 

- X - a numeric field or expression. 
- N - a number in the range 0 to 100. 

### Notes 

- X cannot be an aggregated field or the result of an aggregation function. 
- N can be a decimal value. 

## Example 

 | Example formula | Input | Output 
 | PERCENTILE(Users per day, 50) | 
- 95 
- 100 
- 92 | 95 
 | PERCENTILE(Users per day, 30.5) | 
- 95 
- 100 
- 92 | 93.83 

## Notes 

For BigQuery data sources, PERCENTILE is implemented using the BigQuery APPROX_QUANTILES function. Applying PERCENTILE to data coming from BigQuery may return slightly different results than applying PERCENTILE to the same data coming from other data source types. 

## Related resources 

- Calculated fields 
- Data Studio function list Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
