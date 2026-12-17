# InsureCraft ELT | Week 5

## Project Overview

This project builds on the ETL pipeline we developed in Week 3. The aim was to reproduce the same results using an ELT architecture with Apache Airflow, dbt and PostgreSQL.

We also integrated our Week 4 Streamlit dashboard to visualise the results from the new pipeline.

## What Changed From Week 3?

In Week 3, we extracted the raw data, carried out the transformations using Python and Pandas before loading the results into PostgreSQL.

In Week 5, we loaded the raw data directly into PostgreSQL. We then used dbt to carry out our transformations in SQL, with Airflow managing the entire process.

Our pipeline follows the structure below.

**Data Sources → Airflow → PostgreSQL → dbt → Reconciliation → Streamlit**

## How the Project Works

* **Extraction:** Claims and payments are extracted from PostgreSQL, policyholder information comes from a CSV file, whilst geographical information is retrieved using the Postcodes.io API.
* **Staging:** We clean the raw data, standardise inconsistent values and remove duplicates using SQL alongside reusable dbt macros.
* **Intermediate:** Payments are aggregated into one row per claim to prevent duplicate claims appearing in our final table.
* **Mart:** The staging models are combined into `claims_summary`, where we calculate claim durations, pseudonymise policy IDs and calculate total payments.
* **Reconciliation:** We compare all 16 columns against our Week 3 implementation using `EXCEPT ALL` in both directions.

## Recent Improvements

On 16 December, we made the following improvements to the pipeline.

* [1b1dc8b](https://github.com/Hassan247786/insurecraft/pull/4) Fixed the dbt task ID and introduced additional data quality tests.
* [73ce957](https://github.com/Hassan247786/insurecraft/commit/73ce957) Improved staging transformations, reused the intermediate payments model and ensured duplicate policies were handled consistently.
* [59f3979](https://github.com/Hassan247786/insurecraft/pull/5) Merged our updated ELT implementation, including reconciliation across all 16 columns.

## How to Run the Project

1. Clone the repository into your Airflow sandbox folder.
2. Configure the `.env` file in the project root using the provided database credentials.
3. Set `TARGET_SCHEMA=w5_g5` and `RECONCILE_SCHEMA=w3_reference`.
4. Ensure `policyholders.csv` is available in the `data` folder.
5. Open Airflow and locate `<username>_insurecraft_elt`.
6. Trigger the DAG manually.
7. Confirm all six tasks complete successfully, then check the reconciliation logs.

The pipeline can also be executed without Airflow using `python run_local.py`, provided the database is accessible.

## Running the Streamlit Dashboard

Open the project in VS Code, activate your virtual environment and install the dependencies listed in `requirements.txt`.

Ensure Streamlit is installed.

```bash
pip install streamlit
```

From the project root, run the following command.

```bash
streamlit run dashboard/streamlit_app.py
```

Open http://localhost:8501 in your browser.

The dashboard contains three pages.

* **Headline Numbers** displays overall claims figures, payments and settlement rates.
* **Where Claims Get Stuck** identifies bottlenecks across different regions, perils and processing stages.
* **Claims Over Time** displays historical trends alongside geographical claim locations.

The dashboard connects directly to `w5_g5.claims_summary`, whilst retaining the supplementary Week 4 Databricks analysis from `w4_g1.stage_bottlenecks`.

## Data Quality and Reconciliation

All six dbt models were built successfully. Of the 16 data quality tests, 15 passed with one expected warning and no errors.

The warning identified 492 claims without a matching policyholder. These were excluded using an inner join, consistent with our Week 3 implementation.

Both pipelines produced identical results.

* **Total claims:** 48,610
* **Unique claims:** 48,610
* **Total paid:** £294,170,015.96
* **Duplicate claims:** 0
* **Row differences:** 0

## Key Findings

Our Week 4 analysis identified assessment as a significant bottleneck. Subsidence claims took an average of 45.9 days to be assessed, compared with 7.1 days across other perils.

Claims in the North West also waited considerably longer for assessment, averaging 17.9 days compared with 9.6 days elsewhere.

We would recommend investigating assessment capacity for subsidence claims, particularly in regions experiencing longer waiting times.

## Conclusion

We successfully reproduced the results from Week 3 whilst separating extraction, transformation and orchestration into individual components.

The overall process is now easier to monitor, test and maintain. Our next improvement would be to introduce automated Airflow failure notifications so that any issues can be identified sooner.