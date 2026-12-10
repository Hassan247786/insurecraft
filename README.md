# InsureCraft ELT — week 5 
This project builds on the ETL pipeline developed in Week 3, transitioning to an ELT architecture using Apache Airflow, dbt and PostgreSQL. The results from the final `claims_summary` table are reconciled against the Week 3 Python implementation to ensure consistency between the two pipelines.
## How to Run ##
1. Configure the `.env` file in the root of the repository.
2. Ensure `policyholders.csv` is available at the specified path.
3. Open Airflow and locate `<username>_insurecraft_elt`.
4. Trigger the DAG manually.
5. Check that all tasks complete successfully and verify
   the reconciliation results against Week 3.
## What Changed From Week 3 ##
In Week 3, data was extracted and transformed using Python
and Pandas before being loaded into PostgreSQL.

```mermaid
flowchart LR
    A[("PostgreSQL Claims Data")] --> D
    B[/"Policyholders CSV"/] --> D
    C[/"Postcodes API"/] --> D

    subgraph ETL["Python / Pandas"]
        D["Extract"] --> E["Transform<br/>Clean and Standardise"]
        E --> F["Build Claims Summary"]
        F --> G["Load"]
    end

    G --> H[("PostgreSQL<br/>Target Schema")]
    G --> I[/"Claims Summary CSV"/]

    classDef source fill:#D6EBFF,stroke:#85B6E5,color:#294D70
    classDef process fill:#FCE0EC,stroke:#DA91B1,color:#783D58
    classDef output fill:#E9DDFB,stroke:#AC91D6,color:#584079

    class A,B,C source
    class D,E,F,G process
    class H,I output
```
In Week 5, raw data is loaded directly into PostgreSQL,
with transformations performed using dbt and SQL.
Airflow orchestrates the pipeline and manages task
dependencies.
```mermaid
flowchart LR
    A[("PostgreSQL Claims Data")] --> D
    B[/"Policyholders CSV"/] --> D
    C[/"Postcodes API"/] --> D

    subgraph ELT["Airflow Orchestration"]
        D["Extract and Load"] --> E[("PostgreSQL<br/>Raw Tables")]

        subgraph DBT["dbt / SQL"]
            E --> F["Staging Models<br/>Clean and Standardise"]
            F --> G[("Claims Summary<br/>w5_g5 Schema")]
            G --> H["Data Quality Tests"]
        end

        H --> I["Reconciliation<br/>Against Week 3"]
    end

    classDef source fill:#D6EBFF,stroke:#85B6E5,color:#294D70
    classDef process fill:#FCE0EC,stroke:#DA91B1,color:#783D58
    classDef output fill:#E9DDFB,stroke:#AC91D6,color:#584079

    class A,B,C source
    class D,F,H,I process
    class E,G output
```
The Week 5 architecture reflects a more modern approach to data engineering by separating orchestration from transformation. This makes the pipeline easier to maintain, monitor and test, while allowing independent tasks to run in parallel.
## dbt Lineage Graph ##
The lineage graph shows how the raw tables are transformed
through the staging layer into the final claims summary.
<img width="1822" height="580" alt="image" src="https://github.com/user-attachments/assets/53661a13-8a99-4017-a816-f876fe471412" />

**Staging layer:** Cleans and standardises the raw claims,
payments, policyholder and postcode data.

**Mart layer:** Combines the staging models into
`claims_summary`, containing one row per valid claim.
This includes pseudonymisation of policy IDs, calculation
of claim durations and aggregation of payments.

## Data Quality and Reconciliation

The dbt build completed successfully with all six models built,
11 data quality tests passed, one expected warning and no errors.

The warning identifies 492 orphan claims without a matching
policy in the policyholder export. These are excluded from
the final claims summary using an inner join.

The reconciliation confirms that the key results from
Week 3 and Week 5 match!

| Metric | Week 3 (ETL) | Week 5 (ELT) |
|---|---:|---:|
| Number of claims | 48,610 | 48,610 |
| Total paid | £294,170,015.96 | £294,170,015.96 |
| Claim IDs not found in the other pipeline | 0 | 0 |

## To Do (Stretch Exercises) (maybe we will do??)

- [ ] Implement an Airflow failure notification using `on_failure_callback`.
- [ ] Create an incremental dbt model for payments.
- [ ] Implement a dbt snapshot to track policyholder changes.
- [ ] Connect the Week 4 Streamlit dashboard to the dbt-built `claims_summary`.
