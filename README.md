# Walmart Sales Analysis — SQL & Streamlit

**[Open the live dashboard →](https://walmartsales-dataanalysis.streamlit.app/)**

Explore sales KPIs, temporal patterns, and segment trends directly in your browser.

## Interactive sales dashboard

A Streamlit dashboard complements the SQL analysis with:

- Six KPIs: sales including tax, distinct invoices, units, average invoice, reported gross income, and average rating.
- Date range and branch, city, product line, customer type, gender, and payment filters.
- Interactive daily, weekly, and monthly sales charts, weekday totals, and an hourly heatmap.
- Segment rankings and monthly segment trends with selectable metrics.
- Filtered transaction tables and CSV exports, plus data-quality counts and metric definitions.

### Run locally

Use Python 3.11–3.13 (tested with Python 3.13). From the repository directory:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux instead: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

The dashboard reads the bundled CSV relative to its source file; no database or credentials are required.
Dependency versions are pinned to the tested environment.

### Data handling

The bundled CSV has **10,000 rows but only 1,000 distinct records**: 9,000 exact duplicates
are removed in memory. The source CSV is unchanged. The cleaned total sales are **322,966.749**
in dataset monetary units. Raw SQL totals over all rows will therefore differ from dashboard totals.
The dashboard displays the actual source, rejected, duplicate, and retained row counts.

Dates use **DD-MM-YYYY**, and times use **HH:MM:SS**. Invalid required values are excluded
and counted. Non-identical records sharing an invoice ID remain; invoice counts use distinct IDs.
There is no customer identifier, so invoice counts are not customer counts.
No currency is asserted, and reported gross income is displayed as supplied rather than treated as independently verified profit.

Calendar charts include zero-recorded-sales dates within the selected range. Weekly bins end
Sunday and monthly bins start on the first; date filters can produce partial boundary periods.
Weekday/hour views are totals, not exposure-adjusted averages. Segment ratings are row-weighted means.
This historical dataset is not a live Walmart feed; the original dataset attribution below has not been independently verified.

### Tests

```bash
python -m unittest discover -s tests -v
```

Tests cover date interpretation, duplicate removal, invalid input, KPI arithmetic, calendar gaps,
filtering, incomplete date selection, and dashboard interactions using Streamlit AppTest.

### Deploy

In Streamlit Community Cloud, select this repository and the branch containing the dashboard,
then set **Main file path** to `streamlit_app.py` and use Python 3.13.
Keep `WalmartSalesData.csv`, `sales_data.py`, and `requirements.txt` in the repository root.
The live app is hosted on Streamlit Community Cloud: [Walmart Sales Explorer](https://walmartsales-dataanalysis.streamlit.app/).

---


### 📘 About 
This project aims to explore the Walmart Sales data to understand top performing branches and products, sales trend of of different products, customer behaviour. The aims is to study how sales strategies can be improved and optimized. The dataset was obtained from the Kaggle.

### Purpose of the Project 
The major aim of thie project is to gain insight into the sales data of Walmart to understand the different factors that affect sales of the different branches.

### 📊 About the Data
The dataset was obtained from the Kaggle Walmart Sales Forecasting Competition. This dataset contains sales transactions from a three different branches of Walmart, respectively located in Mandalay, Yangon and Naypyitaw. The data contains 17 columns and 10000 rows

### Analysis List
Product Analysis
Conduct analysis on the data to understand the different product lines, the products lines performing best and the product lines that need to be improved.

Sales Analysis
This analysis aims to answer the question of the sales trends of product. The result of this can help use measure the effectiveness of each sales strategy the business applies and what modificatoins are needed to gain more sales.

Customer Analysis
This analysis aims to uncover the different customers segments, purchase trends and the profitability of each customer segment.

### ✅ Approach
Data Wrangling: This is the first step where inspection of data is done to make sure NULL values and missing values are detected and data replacement methods are used to replace, missing or NULL values.
Build a database
Create table and insert the data.
Select columns with null values in them. There are no null values in our database as in creating the tables, we set NOT NULL for each field, hence null values are filtered out.
Feature Engineering: This will help use generate some new columns from existing ones.
Add a new column named time_of_day to give insight of sales in the Morning, Afternoon and Evening. This will help answer the question on which part of the day most sales are made.
Add a new column named day_name that contains the extracted days of the week on which the given transaction took place (Mon, Tue, Wed, Thur, Fri). This will help answer the question on which week of the day each branch is busiest.
Add a new column named month_name that contains the extracted months of the year on which the given transaction took place (Jan, Feb, Mar). Help determine which month of the year has the most sales and profit.
Exploratory Data Analysis (EDA): Exploratory data analysis is done to answer the listed questions and aims of this project.

### Business queries
Generic Question
How many unique cities does the data have?
In which city is each branch?

Product
How many unique product lines does the data have?
What is the most common payment method?
What is the most selling product line?
What is the total revenue by month?
What month had the largest COGS?
What product line had the largest revenue?
What is the city with the largest revenue?
What product line had the largest VAT?
Fetch each product line and add a column to those product line showing "Good", "Bad". Good if its greater than average sales
Which branch sold more products than average product sold?
What is the most common product line by gender?
What is the average rating of each product line?

Sales
Number of sales made in each time of the day per weekday
Which of the customer types brings the most revenue?
Which city has the largest tax percent/ VAT (Value Added Tax)?
Which customer type pays the most in VAT?

Customer
How many unique customer types does the data have?
How many unique payment methods does the data have?
What is the most common customer type?
Which customer type buys the most?
What is the gender of most of the customers?
What is the gender distribution per branch?
Which time of the day do customers give most ratings?
Which time of the day do customers give most ratings per branch?
Which day fo the week has the best avg ratings?
Which day of the week has the best average ratings per branch?
