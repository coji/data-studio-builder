---
source_claim_id: SC-38
title: Dimension control
url: https://docs.cloud.google.com/data-studio/dimension-control
fetched_at: 2026-07-16T12:22:31+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# Dimension control Stay organized with collections Save and categorize content based on your preferences. 

The dimension control lets report viewers change the dimension on one or more charts without needing to edit the report. Using a dimension control eliminates the need to create separate charts and reports to show related data and different levels of granularity. 

## Add a dimension control to your report 

To add a dimension control to a report, follow these steps: 
- Edit your report. 
- In the toolbar, select Add a control . 
- Select Dimension control , and then place the control on your report. 
- On the right, configure the chart using the properties panel . 
- Select the data source that this dimension controller should use. 
- Add one or more dimensions that viewers should be able to swap between. 

## How the dimension control works 

When a viewer selects a dimension in the dimension control, all charts in the dimension control's scope will use the selected dimension. Then, all affected charts will reload their data. 
If a chart has no dimensions, then it won't be updated. If a chart has more than one dimension, the dimension control only affects the first dimension. 
You can have multiple dimension controls in a single report. If a viewer selects a dimension in a dimension control, and that dimension has a different value in another dimension control in the same scope, then the value of the other dimension control will be cleared. 

## Dimension control scope 

By default, a dimension control affects all charts on the current page of the report that use the control's data source. 
To limit the scope of the dimension control, group the dimension control with one or more charts. 
Ungrouped dimension controls will ignore any charts that are grouped with a dimension control. 
To expand the scope of the dimension control to the entire report, make it a report-level component. 

## Use cases 

The application of the dimension control is demonstrated in the following use cases. 

### Change geographical granularity 

Suppose your organization tracks purchases by location. Using a dimension control, you could allow users to swap among the Country , State , and City dimensions for varying granularity. 

### Change product granularity 

Suppose you have a dataset with purchase data, and each product has a Product Type, a Product Brand , and a Product Name. Using a dimension control, you could allow users to simultaneously update multiple charts on a report to swap among the three product granularities. 

## Related resources 

- Configure report components Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
