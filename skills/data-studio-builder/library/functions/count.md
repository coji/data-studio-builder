---
function: count
url: https://docs.cloud.google.com/data-studio/count
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# COUNT Stay organized with collections Save and categorize content based on your preferences. 

The COUNT function counts the number of items in a field. 

## Syntax 

COUNT( X ) 

### Parameters 

- X - a field or expression that contains the items to be counted. 

## How the COUNT function works 

The COUNT function takes one parameter, which can be the name of a metric, dimension, or an expression of any type. COUNT returns the total number of items in that field or expression, including duplicates. 
To count only unique items, use COUNT_DISTINCT or APPROX_COUNT_DISTINCT . 
There are 2 other ways to apply this function: 
- In a data source, change a field's Aggregation type to Count . 
- in a report, edit the field's aggregation in a chart. 

## Examples 

COUNT(Page) - counts the number of non-unique values in the Page dimension. 

## Limits of COUNT 

You can't apply this function to a pre-aggregated field ( Aggregation type of Auto ), or to an expression which is the result of another aggregation function. For example, a formula such as COUNT(SUM(x)) will produce an error. 

## Related resources 

- Calculated fields 
- Data Studio function list Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
