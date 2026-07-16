---
function: approxcountdistinct
url: https://docs.cloud.google.com/data-studio/approxcountdistinct
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback Stay organized with collections Save and categorize content based on your preferences. 

# APPROX_COUNT_DISTINCT 

The APPROX_COUNT_DISTINCT function counts the approximate number of unique items in a field. Note: APPROX_COUNT_DISTINCT is available only when your data comes from a BigQuery data source. For other data source types, use COUNT_DISTINCT . 

## Syntax 

APPROX_COUNT_DISTINCT( X ) 

### Parameters 

- field_expression - a field or expression that contains the items to be counted. 

## How the APPROX_COUNT_DISTINCT function works 

The APPROX_COUNT_DISTINCT function takes one parameter, which can be the name of a metric, dimension, or expression of any type. APPROX_COUNT_DISTINCT returns the approximate number of unique items in that field or expression. 
APPROX_COUNT_DISTINCT is more efficient in terms of query processing than COUNT_DISTINCT , but returns less exact results. If your dataset is very large, or if the performance of your report is more important than exact counts, consider using APPROX_COUNT_DISTINCT . Using APPROX_COUNT_DISTINCT instead of COUNT_DISTINCT can also help reduce query costs when using BigQuery data sources. 
For an in-depth explanation of how approximate aggregation works, see the BigQuery documentation . 

## Example 

APPROX_COUNT_DISTINCT( Page ) - counts the approximate number of unique values in the Page dimension. 

## Limits of APPROX_COUNT_DISTINCT 

The APPROX_COUNT_DISTINCT function is available only when used with BigQuery data sources. 

For data sources which don't support APPROX_COUNT_DISTINCT , APPROX_COUNT_DISTINCT will act like COUNT_DISTINCT . 

You can't apply this function to a pre-aggregated metric ( Aggregation type of Auto ), or to an expression that is the result of another aggregation function. For example, a formula such as APPROX_COUNT_DISTINCT(Sessions) in a Google Analytics data source will produce an error. 

## Related resources 

- Calculated fields 
- Data Studio function list Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
