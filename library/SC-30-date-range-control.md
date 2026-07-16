---
source_claim_id: SC-30
title: Date range control
url: https://docs.cloud.google.com/data-studio/date-range-control
fetched_at: 2026-07-16T12:22:31+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# Date range control Stay organized with collections Save and categorize content based on your preferences. 

The date range control is a customizable calendar widget that lets you adjust the timeframe of a report without editing the configuration. This gives you a way to let your viewers to select the dates they want to see. 

## Add a date range control to a report 

To add a date range control to a report, follow these steps: 
- Edit your report . 
- In the toolbar, select Add a control . 
- Select the Date range control icon and then place the control on the report. 
- On the right, in the Date range control Properties panel, set the default date range or leave it set to Auto date range . 
- Use the STYLE tab options to change the look of the control as it appears on the report. 

## How date range controls work 

The date range control lets you select the dates you want to see in the report. You can define a custom date range by choosing start and end dates, or you can select from a list of predefined ranges, including options such as Yesterday, Last 7 days (including today), Last quarter, and Year to Date. 

### Default date range 

When you first add a date range control to your report, it uses the default date range provided by the data source (which in turn, depends on the connector used by that data source). For example, the Google Analytics connector defaults to last 28 days, whereas the Google Sheets connector defaults to providing all the data contained in the sheet. You can override this default by changing the control's Default date range setting. 
Learn more about setting date ranges . 

### Date range controls and data sources 

To add a date range control to a report, at least one of the data sources attached to the report must have a date dimension. Date range controls only affect charts built on data sources that have a date dimension. 

#### Multiple date fields in a chart 

If a chart's data source contains more than one date or timestamp field (for example, Order Date and Ship Date ), the date range control affects only the field that you specify as the Date Range Dimension for that chart. You can set this value in the chart's Setup panel. 

#### Multiple tables with different date fields 

A single date range control can filter multiple tables or charts even if they use different date fields or come from different data sources. Each table or chart responds to the date range control, which uses each table's own Date Range Dimension setting. For example, Table A could use created_at as its date range dimension, while Table B could use timestamp_utc . The date range control will filter both tables based on the same selected time period, and use each table's respective date field. 
To set up multiple date filters on a single report, consider setting up parameters . 

### Date range control scope 

A date range control governs all the charts on the page. You can limit the scope of the date range control in one of the following ways: 
- By setting a date range property for an individual chart to override the date range control 
- By grouping a date range control with a chart that limits the date range control to that chart. Any non-grouped charts are not affected by the date range control. 

## Related resources 

- About dates and time in Data Studio 
- About controls Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
