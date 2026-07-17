---
function: parsedate
url: https://docs.cloud.google.com/data-studio/parsedate
fetched_at: 2026-07-16T12:34:18+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback Stay organized with collections Save and categorize content based on your preferences. 

# PARSE_DATE 

Converts text to a date. 

## Sample usage 

PARSE_DATE("%x", DateText) 

## Syntax 

PARSE_DATE( format_string , text ) 

### Parameters 

format_string - A string representation of the format of your date field. See Format elements for date and time parts for a list of format elements that this function supports. 
text - a text representation of a date. 

## Return data type 

Date 

## Example 

In these examples, DateText is a field containing a text date. Use the format_string field to specify the format of that text string. Applying PARSE_DATE to the text field returns a Date value. 
 | Example formula | Input | Output 
 | PARSE_DATE("%m/%d/%y", DateText) | 12/25/08 | 2008-12-25 
 | PARSE_DATE("%d%m%Y", DateText) | 25122008 | 2008-12-25 

## Notes 

When using PARSE_DATE , keep the following in mind: 
- Unspecified fields . Any unspecified field is initialized from 1970-01-01. 
- Case insensitive names . Names, such as Monday, February, and so on, are case insensitive. 
- Whitespace . One or more consecutive white spaces in the format string matches zero or more consecutive white spaces in the date string. In addition, leading and trailing white spaces in the date string are always allowed -- even if they are not in the format string. 
- Format precedence . When two (or more) format elements have overlapping information (for example both %F and %Y affect the year), the last one generally overrides any earlier ones. 
This function supports format elements, but does not have full support for %Q, %a, %A, %g, %G, %j, %u, %U, %V, %w, and %W. 

## Related resources 

- Dates and times 
- Calculated fields 
- Data Studio function list Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
