---
function: avg
url: https://docs.cloud.google.com/data-studio/avg
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# AVG Stay organized with collections Save and categorize content based on your preferences. 

The AVG function calculates the average value of a numeric field. 

## Syntax 

AVG( X ) 

### Parameters 

- X - a field or expression that evaluates to an unaggregated number. 

## How the AVG function works 

The AVG function takes 1 parameter, which must be the name of a numeric field, or a numeric expression. AVG returns the average for all values of that field or expression. 
You can't apply this function to a pre-aggregated field (Aggregation equals Auto ), or to an expression which is the result of another aggregation function. For example, a formula such as AVG(SUM(x)) will produce an error. Note: This function can be applied in one of the following ways: 
- In a data source, change a field's Aggregation to Average . 
- In a report, edit the field's aggregation in a chart. 

## Examples 

In these examples, the parameters passed to AVG are unaggregated numeric dimensions (i.e., they have an Aggregation type of None ). 
 | Example formula | Input | Output 
 | AVG(Latency) | 
- 0.02 
- 0.07 
- 0.09 | 0.06 
 | AVG(CASE WHEN My Dimension < 1 THEN.5 WHEN My Dimension >= 1 AND My Dimension < 5 THEN 1 ELSE 2 END) | 
- 0 
- 0.5 
- 3 
- 5 | 1 

## Related resources 

- Calculated fields 
- Data Studio function list Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
