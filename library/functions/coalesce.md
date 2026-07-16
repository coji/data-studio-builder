---
function: coalesce
url: https://docs.cloud.google.com/data-studio/coalesce
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback Stay organized with collections Save and categorize content based on your preferences. 

# COALESCE 

Use COALESCE to replace null values with a more meaningful default value. 

## Sample usage 

COALESCE(Field1, Field2, Field3) 

## Syntax 

COALESCE( field_expression [, field_expression ,...]) 

### Parameters 

- field_expression - a field or expression. All field_expressions must be of the same type. 

## Example 

Suppose you are tracking multiple racers across multiple heats in a competition. Racers might sit out heats for various reasons. You want to create a First_Time field that contains each racer's first results. 
Here's the race data. 
 | 
Racer | 
Heat1 | 
Heat2 | 
Heat3 
 | Racer X | | 38.22 | 37.61 
 | Racer Y | 41.33 | | 38.04 
 | Racer Z | 39.27 | 39.04 | 38.85 
Use the following formula in the First_Time field to get the first non-null value from the Heat columns: 
COALESCE(Heat1, Heat2, Heat3) 
Results: 
 | 
Racer | 
Heat1 | 
Heat2 | 
Heat3 | First_Time 
 | Racer X | null | 38.22 | 37.61 | 38.22 
 | Racer Y | 41.33 | null | 38.04 | 41.33 
 | Racer Z | 39.27 | 39.04 | 38.85 | 39.27 Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-04-14 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-04-14 UTC."],[],[]]
