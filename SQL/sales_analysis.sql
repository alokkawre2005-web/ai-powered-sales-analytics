-- ============================================================================
-- PROJECT: Sales Analytics (MySQL)
-- PURPOSE: Explore sales, profit, customers, products, orders, and trends.
-- SOURCE:  sales_analytics.superstore_sales
-- NOTE:    Run queries individually or by section as needed.
-- ============================================================================
--
-- SECTION 01 | DATASET CHECK AND QUICK OVERVIEW
-- ==========================================================================
-- Dataset row count
SELECT COUNT(*) AS total_rows
FROM sales_analytics.superstore_sales;

--
-- SECTION 02 | CATEGORY, REGION, AND PRODUCT OVERVIEW
-- ==========================================================================
-- 2. Category-wise Sales and Profit Analysis

SELECT
    Category,
    SUM(Sales) AS total_sales,
    SUM(Profit) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY Category
ORDER BY total_sales DESC;
-- 3. Region-wise Sales and Profit Analysis

SELECT
    Region,
    SUM(Sales) AS total_sales,
    SUM(Profit) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY Region
ORDER BY total_sales DESC;
-- 4. Top 10 Most Profitable Products

SELECT
    `Product Name`,
    SUM(Sales) AS total_sales,
    SUM(Profit) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Product Name`
ORDER BY total_profit DESC
LIMIT 10;


--
-- SECTION 03 | MONTHLY SALES AND PROFIT TRENDS
-- ==========================================================================
-- 5. Monthly Sales Trend Analysis

SELECT
    DATE_FORMAT(`Order Date`, '%Y-%m') AS sales_month,
    SUM(Sales) AS total_sales,
    SUM(Profit) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY DATE_FORMAT(`Order Date`, '%Y-%m')
ORDER BY sales_month;

-- Check actual Order Date format

SELECT `Order Date`
FROM sales_analytics.superstore_sales
LIMIT 10;

-- 6A. Highest Sales Month (repeated query retained)

SELECT
    DATE_FORMAT(`Order Date`, '%Y-%m') AS sales_month,
    SUM(Sales) AS total_sales,
    SUM(Profit) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY DATE_FORMAT(`Order Date`, '%Y-%m')
ORDER BY total_sales DESC
LIMIT 1;
-- 6. Highest Sales Month

SELECT
    DATE_FORMAT(`Order Date`, '%Y-%m') AS sales_month,
    SUM(Sales) AS total_sales,
    SUM(Profit) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY DATE_FORMAT(`Order Date`, '%Y-%m')
ORDER BY total_sales DESC
LIMIT 1;

-- 7. Highest Profit Month

SELECT
    DATE_FORMAT(`Order Date`, '%Y-%m') AS sales_month,
    SUM(Sales) AS total_sales,
    SUM(Profit) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY DATE_FORMAT(`Order Date`, '%Y-%m')
ORDER BY total_profit DESC
LIMIT 1;

--
-- SECTION 04 | CATEGORY, SEGMENT, CUSTOMER, AND PRODUCT ANALYSIS
-- ==========================================================================
-- 8. Sub-Category-wise Sales and Profit Analysis

SELECT
    `Sub-Category`,
    SUM(Sales) AS total_sales,
    SUM(Profit) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Sub-Category`
ORDER BY total_profit DESC;

-- 9. Loss-Making Sub-Categories Analysis

SELECT
    `Sub-Category`,
    SUM(Sales) AS total_sales,
    SUM(Profit) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Sub-Category`
HAVING SUM(Profit) < 0
ORDER BY total_profit ASC;

-- 10. Segment-wise Sales and Profit Analysis

SELECT
    Segment,
    SUM(Sales) AS total_sales,
    SUM(Profit) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY Segment
ORDER BY total_sales DESC;

-- Step 11: Average Order Value Analysis

SELECT
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(
        SUM(Sales) / COUNT(DISTINCT `Order ID`),
        2
    ) AS average_order_value
FROM sales_analytics.superstore_sales;

-- Step 12: Shipping Mode-wise Sales and Profit Analysis

SELECT
    `Ship Mode`,
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Ship Mode`
ORDER BY total_sales DESC;

-- Step 13: Region-wise Sales and Profit Analysis

SELECT
    Region,
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY Region
ORDER BY total_sales DESC;

-- Step 14: Discount Analysis

SELECT
    Discount,
    COUNT(*) AS total_records,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(AVG(Profit), 2) AS average_profit
FROM sales_analytics.superstore_sales
GROUP BY Discount
ORDER BY Discount;

-- Step 15: Top 10 Customers by Sales

SELECT
    `Customer ID`,
    `Customer Name`,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Customer ID`, `Customer Name`
ORDER BY total_sales DESC
LIMIT 10;

-- Step 16: Top 10 Customers by Profit

SELECT
    `Customer ID`,
    `Customer Name`,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Customer ID`, `Customer Name`
ORDER BY total_profit DESC
LIMIT 10;

-- Step 17: Top 10 Products by Sales

SELECT
    `Product Name`,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Product Name`
ORDER BY total_sales DESC
LIMIT 10;

-- Step 18: Top 10 Products by Profit

SELECT
    `Product Name`,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Product Name`
ORDER BY total_profit DESC
LIMIT 10;

-- Step 19: Top 10 Products by Quantity Sold

SELECT
    `Product Name`,
    SUM(Quantity) AS total_quantity_sold,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Product Name`
ORDER BY total_quantity_sold DESC
LIMIT 10;

-- Step 20: Order Priority Analysis

SELECT
    `Order Priority`,
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Order Priority`
ORDER BY total_sales DESC;


--
-- SECTION 05 | ORDER TRENDS AND PROFIT MARGINS
-- ==========================================================================
-- Step 21: Monthly Order Trend Analysis

SELECT
    DATE_FORMAT(`Order Date`, '%Y-%m') AS order_month,
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales
FROM sales_analytics.superstore_sales
GROUP BY DATE_FORMAT(`Order Date`, '%Y-%m')
ORDER BY order_month;

-- Step 22: Year-wise Sales and Profit Analysis

SELECT
    YEAR(`Order Date`) AS order_year,
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY YEAR(`Order Date`)
ORDER BY order_year;

-- Step 23: Category-wise Profit Margin Analysis

SELECT
    Category,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(
        (SUM(Profit) / NULLIF(SUM(Sales), 0)) * 100,
        2
    ) AS profit_margin_percent
FROM sales_analytics.superstore_sales
GROUP BY Category
ORDER BY profit_margin_percent DESC;



-- Step 24: Sub-Category-wise Profit Margin Analysis

SELECT
    `Sub-Category`,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(
        (SUM(Profit) / NULLIF(SUM(Sales), 0)) * 100,
        2
    ) AS profit_margin_percent
FROM sales_analytics.superstore_sales
GROUP BY `Sub-Category`
ORDER BY profit_margin_percent DESC;


--
-- SECTION 06 | SCHEMA CHECK AND GEOGRAPHIC ANALYSIS
-- ==========================================================================
-- Supporting Check: Available Columns for Return Analysis

SHOW COLUMNS FROM sales_analytics.superstore_sales;

-- Step 25: Top 10 Customers by Order Frequency

SELECT
    `Customer ID`,
    `Customer Name`,
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales
FROM sales_analytics.superstore_sales
GROUP BY `Customer ID`, `Customer Name`
ORDER BY total_orders DESC
LIMIT 10;

-- Step 26: State-wise Sales and Profit Analysis

SELECT
    State,
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY State
ORDER BY total_sales DESC;


-- Step 27: City-wise Sales and Profit Analysis

SELECT
    City,
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY City
ORDER BY total_sales DESC
LIMIT 20;

--
-- SECTION 07 | DISCOUNTS AND SHIPPING
-- ==========================================================================
-- Step 28: Average Discount by Category

SELECT
    Category,
    ROUND(AVG(Discount) * 100, 2) AS average_discount_percent,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY Category
ORDER BY average_discount_percent DESC;


-- Step 29: Average Shipping Duration by Ship Mode

SELECT
    `Ship Mode`,
    ROUND(
        AVG(DATEDIFF(`Ship Date`, `Order Date`)),
        2
    ) AS average_shipping_days,
    MIN(DATEDIFF(`Ship Date`, `Order Date`)) AS minimum_shipping_days,
    MAX(DATEDIFF(`Ship Date`, `Order Date`)) AS maximum_shipping_days
FROM sales_analytics.superstore_sales
GROUP BY `Ship Mode`
ORDER BY average_shipping_days;

--
-- SECTION 08 | CONTRIBUTIONS AND LOSS ANALYSIS
-- ==========================================================================
-- Step 30: Sales Contribution by Category

SELECT
    Category,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(
        SUM(Sales) * 100 /
        (SELECT SUM(Sales)
         FROM sales_analytics.superstore_sales),
        2
    ) AS sales_contribution_percent
FROM sales_analytics.superstore_sales
GROUP BY Category
ORDER BY sales_contribution_percent DESC;

-- Step 31: Profit Contribution by Category

SELECT
    Category,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(
        SUM(Profit) * 100 /
        NULLIF(
            (SELECT SUM(Profit)
             FROM sales_analytics.superstore_sales),
            0
        ),
        2
    ) AS profit_contribution_percent
FROM sales_analytics.superstore_sales
GROUP BY Category
ORDER BY profit_contribution_percent DESC;

-- Step 32: Loss-Making Products Analysis

SELECT
    `Product Name`,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Product Name`
HAVING SUM(Profit) < 0
ORDER BY total_profit ASC
LIMIT 20;

-- Step 33: High-Sales, Low-Profit Products

SELECT
    `Product Name`,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(
        SUM(Profit) * 100 / NULLIF(SUM(Sales), 0),
        2
    ) AS profit_margin_percent
FROM sales_analytics.superstore_sales
GROUP BY `Product Name`
HAVING SUM(Sales) > 1000
   AND SUM(Profit) > 0
ORDER BY profit_margin_percent ASC
LIMIT 20;

-- Step 34: Discount Impact on Profit

SELECT
    Discount,
    COUNT(*) AS total_records,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(AVG(Profit), 2) AS average_profit
FROM sales_analytics.superstore_sales
GROUP BY Discount
ORDER BY Discount;

--
-- SECTION 09 | MULTI-DIMENSIONAL SALES ANALYSIS
-- ==========================================================================
-- Step 35: Category-wise and Segment-wise Analysis

SELECT
    Category,
    Segment,
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY Category, Segment
ORDER BY Category, total_sales DESC;

-- Step 36: Category-wise and Region-wise Analysis

SELECT
    Region,
    Category,
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY Region, Category
ORDER BY Region, total_sales DESC;

-- Step 37: Sub-Category-wise and Segment-wise Analysis

SELECT
    `Sub-Category`,
    Segment,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY `Sub-Category`, Segment
ORDER BY `Sub-Category`, total_sales DESC;

-- Step 38: Year-wise Category Sales Analysis

SELECT
    YEAR(`Order Date`) AS order_year,
    Category,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY YEAR(`Order Date`), Category
ORDER BY order_year, total_sales DESC;

-- Step 39: Year-wise Segment Sales Analysis

SELECT
    YEAR(`Order Date`) AS order_year,
    Segment,
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit
FROM sales_analytics.superstore_sales
GROUP BY YEAR(`Order Date`), Segment
ORDER BY order_year, total_sales DESC;

--
-- SECTION 10 | ORDER PROFITABILITY AND BUSINESS SUMMARY
-- ==========================================================================
-- Step 40: Order-level Profitability Analysis

SELECT
    `Order ID`,
    ROUND(SUM(Sales), 2) AS order_sales,
    ROUND(SUM(Profit), 2) AS order_profit,
    CASE
        WHEN SUM(Profit) > 0 THEN 'Profitable'
        WHEN SUM(Profit) < 0 THEN 'Loss-Making'
        ELSE 'Break-Even'
    END AS order_status
FROM sales_analytics.superstore_sales
GROUP BY `Order ID`
ORDER BY order_profit ASC
LIMIT 20;

-- Step 41: Overall Business Performance Summary

SELECT
    COUNT(DISTINCT `Order ID`) AS total_orders,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(
        SUM(Sales) / COUNT(DISTINCT `Order ID`),
        2
    ) AS average_order_value,
    ROUND(
        SUM(Profit) * 100 / NULLIF(SUM(Sales), 0),
        2
    ) AS overall_profit_margin_percent
FROM sales_analytics.superstore_sales;

--
-- SECTION 11 | FINAL DATA QUALITY AND KPI VALIDATION
-- ============================================================================
-- Step 42: Validate the SQL table against the cleaned Phase 2 dataset.
-- Expected Phase 2 row count: 51,290. Blank Postal Code values are expected
-- in this source, so Postal Code is intentionally excluded from null checks.

SELECT
    COUNT(*) AS total_rows,
    CASE
        WHEN COUNT(*) = 51290 THEN 'MATCH - Phase 2 row count'
        ELSE 'CHECK - row count differs from Phase 2'
    END AS phase_2_row_count_check,
    COUNT(DISTINCT `Row ID`) AS distinct_row_ids,
    CASE
        WHEN COUNT(*) = COUNT(DISTINCT `Row ID`) THEN 'PASS - Row ID is unique'
        ELSE 'CHECK - duplicate Row IDs found'
    END AS row_id_uniqueness_check,
    COUNT(DISTINCT `Order ID`) AS distinct_orders,
    MIN(`Order Date`) AS first_order_date,
    MAX(`Order Date`) AS last_order_date,
    SUM(CASE WHEN `Order ID` IS NULL THEN 1 ELSE 0 END) AS null_order_ids,
    SUM(CASE WHEN `Order Date` IS NULL THEN 1 ELSE 0 END) AS null_order_dates,
    SUM(CASE WHEN `Ship Date` IS NULL THEN 1 ELSE 0 END) AS null_ship_dates,
    SUM(CASE WHEN Sales IS NULL THEN 1 ELSE 0 END) AS null_sales_values,
    SUM(CASE WHEN Profit IS NULL THEN 1 ELSE 0 END) AS null_profit_values,
    SUM(CASE WHEN `Ship Date` < `Order Date` THEN 1 ELSE 0 END) AS invalid_shipping_dates,
    SUM(CASE WHEN Sales < 0 THEN 1 ELSE 0 END) AS negative_sales_rows,
    SUM(CASE WHEN Quantity <= 0 THEN 1 ELSE 0 END) AS nonpositive_quantity_rows,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(SUM(Sales) / NULLIF(COUNT(DISTINCT `Order ID`), 0), 2) AS average_order_value,
    ROUND(SUM(Profit) * 100 / NULLIF(SUM(Sales), 0), 2) AS overall_profit_margin_percent
FROM sales_analytics.superstore_sales;

SHOW COLUMNS FROM sales_analytics.superstore_sales;
SELECT
    `Row ID`,
    `Order ID`,
    `Order Date`,
    `Ship Date`,
    `Shipping Days`,
    DATEDIFF(`Ship Date`, `Order Date`) AS calculated_shipping_days
FROM sales_analytics.superstore_sales
WHERE `Ship Date` < `Order Date`
LIMIT 10;