# InsureCraft ELT — week 5 starter (cp3)
Airflow extracts and loads; dbt transforms. Read `docs/brief.md`.
- `dags/insurecraft_elt.py` — finish the TODOs. The DAG ID gets your username automatically. Task code is ready in `dags/insurecraft_etl/elt_tasks.py`.
- `dbt/insurecraft/` — sources, macros, `stg_claim_payments` and `stg_postcodes` are done; finish `stg_claims`, `stg_policyholders`, `claims_summary` and the tests.
- `python run_local.py` runs the pipeline without Airflow for debugging (needs `.env`).

**this is a work in progress:) and very informal**
## How to Run ##

## What changed from Week 3 ##
In Week 3, we used Python and Pandas to extract, transform
and load the data (ETL).

In Week 5, we moved towards an ELT architecture using Airflow, DBT and SQL
### DBT lineage graph ###
The lineage graph shows how the raw tables are transformed
through the staging layer into the final claims summary.
<img width="1822" height="580" alt="image" src="https://github.com/user-attachments/assets/53661a13-8a99-4017-a816-f876fe471412" />
i guess briefly mention whats in the staging layer and the mart, I didn't use the intermediate layer for the claims summary (soz hassan)
