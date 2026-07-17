---
source_claim_id: SC-40
title: Chart cross-filtering
url: https://docs.cloud.google.com/data-studio/chart-cross-filtering
fetched_at: 2026-07-16T12:22:31+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# Chart cross-filtering Stay organized with collections Save and categorize content based on your preferences. 

Cross-filtering lets you interact with one chart and apply that interaction as a filter to other charts in the report. These cross-filters, along with other filter controls and quick filters, are displayed in the filter bar. When cross-filtering is turned on for a chart, you can filter the report by interacting with that chart in two ways: 
- Click one or more dimension values in the chart. 
- Select an area by clicking and dragging your mouse across a time series, line chart, or area chart. Note: You can also let people drill down into your data . 

## How cross-filtering works 

Cross-filtering works in the same way as other controls. For example, a pie chart based on the Country dimension lets you filter your report in the same way as a drop-down list control based on the Country dimension. Brushing a time series acts in the same way as a date range control. 
Cross-filtering can be restricted to groups, just like other controls. 

## Enable cross-filtering 

Cross-filtering is turned on for most connector types by default. However, to improve performance, Ads-related connectors have cross-filtering turned off. 

### Turn cross-filtering on or off 

- Edit your report . 
- Select a chart. 
- On the right, scroll to the bottom of the DATA properties panel. 
- In the Chart interactions section, click Cross-filtering . 
- Repeat these steps for each chart you want to use as a filter. 

## Reset chart filters 

You can reset a chart filter to the default in several ways: 
- Right-click the chart, then select Reset Action . 
- Deselect the selected dimensions by clicking them. 
- Click somewhere on the border of chart you are filtering by. 
- Clear or reset the filter bar , which also resets any applied chart cross-filters. 

## Limits of chart interactions 

- Cross-filtering isn't available in scorecards or bullet charts. 
- You can't cross filter by the "Others" category. 
- Cross-filtering is subject to the same limits as other controls in terms of filtering across data sources . Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-04-14 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-04-14 UTC."],[],[]]
