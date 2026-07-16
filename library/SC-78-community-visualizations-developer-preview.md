---
source_claim_id: SC-78
title: Community visualizations (developer preview)
url: https://docs.cloud.google.com/data-studio/community-visualizations-developer-preview
fetched_at: 2026-07-16T12:30:34+00:00
---

Looker Studio is now called Data Studio. Learn more about this change . 

- Home 

Documentation 

Data analytics 

Data Studio 

Guides Send feedback 

# Community visualizations (Developer Preview) Stay organized with collections Save and categorize content based on your preferences. 

Community visualizations are charts created by third-party developers that work with your data and can be configured just like Data Studio's default charts. Warning: Community visualizations display data from your data source. Although the community visualization can't access your data directly, you should still be sure you trust the developer of any community visualizations you add to your reports. 
This feature is in Beta and is intended to let you try out community visualizations and give us feedback. Learn more about the Community Visualization Program in the developer documentation . Available visualizations can be found in the Community Visualizations Gallery . 

## Add a community visualization to your report 
Note: To use third-party community visualizations in your report, the data source must use Owner's credentials . 
- Edit your report . 
- In the toolbar, click Community visualizations and components . 

Select a visualization. 
You can select from featured visualization, visualizations you've already added to the report, or click + Explore more to select a visualization from the Community Gallery. 

If prompted, grant your consent to allow the visualization to show data. 

### If you consent 

All components in the report based on the community visualization are able to show data. You can revoke your consent at any time. 

### If you don't consent 

All components in the report based on the community visualization show only the consent request. They won't show any data. 

### Add a community visualization to your report by ID 

You can test your own community visualization by entering a manifest path. 
- Edit your report . 
- In the toolbar, click Community visualizations and components . 
- Click + Explore more to open the Community Gallery. 
- In the top left, click Build your own visualization. 
- Under Test and add your community visualization , enter the Manifest Path and then click Submit. 
- Click a visualization to add it to your report. 
Once you've added a community visualization, you can copy it within the report, or copy and paste it to another report. 

## Manage visualizations resources 

When you add a new community visualization, Data Studio adds a resource for that visualization to the report. The individual community components that you place on the canvas are instances of the resource for that particular visualization. 

### Delete community visualizations from a report 

To delete a community visualization component from the report canvas, select that component and press Delete . 
Deleting a selected community component from the canvas deletes only that particular component. Deleting the component doesn't remove the resource or revoke consent to use that resource. 

### Revoke consent from a community visualization 

To completely remove the community visualization resource: 
- Click Resource > Manage community visualizations . 
- Locate the visualization resource, then click Revoke . 
- In the upper right, click X CLOSE . 
- Delete any visualizations that use the revoked resource. Tip: If you change your mind, you can restore the resource by clicking Allow in any broken components. 

## Turn off community visualizations in your data source 

Community visualizations are turned on by default in data sources that use Owner's credentials. To turn off community visualizations: 
- Edit your data source. 
- In the top right, click Community visualizations access . 
- Select Community visualization access: OFF . 

## Copy a report with community visualizations 

Copying a report with community visualizations also copies those visualizations to the new report. You'll need to provide consent for community visualizations in the new report before they can show data. 

## Community visualizations built by Google 

Several of the available community visualizations are built by Google, using the same process as other community visualizations. These include the Gauge, Waterfall, and Candlestick charts. Because these visualizations are built by Google, you don't need to provide consent to use them. In addition, Community visualizations built by Google may use either Viewer's credentials or Owner's credentials to access the data. 

## Related resources 

Community connectors Send feedback 

Except as otherwise noted, the content of this page is licensed under the Creative Commons Attribution 4.0 License , and code samples are licensed under the Apache 2.0 License . For details, see the Google Developers Site Policies . Java is a registered trademark of Oracle and/or its affiliates. 
Last updated 2026-07-10 UTC. 
Need to tell us more? [[["Easy to understand","easyToUnderstand","thumb-up"],["Solved my problem","solvedMyProblem","thumb-up"],["Other","otherUp","thumb-up"]],[["Hard to understand","hardToUnderstand","thumb-down"],["Incorrect information or sample code","incorrectInformationOrSampleCode","thumb-down"],["Missing the information/samples I need","missingTheInformationSamplesINeed","thumb-down"],["Other","otherDown","thumb-down"]],["Last updated 2026-07-10 UTC."],[],[]]
