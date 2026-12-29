# U.S. Health Insurance Claim Denial & Appeal Analytics (AWS + DuckDB + AI Policy Copilot)

End-to-end Healthcare Revenue Cycle Management (RCM) data engineering and Generative AI portfolio project analyzing real **CMS Marketplace Transparency in Coverage PUF (2027)** data across 4,542 health plans (`Ind_QHP`, `Ind_SADP`, and `SHOP`), paired with an event-driven **AWS S3 + Lambda** ingestion pipeline and a **grounded Gemini AI Policy Copilot** built in Streamlit.

## Architecture

```text
CMS Transparency in Coverage PUF (.xlsx)
              |
              v
      Amazon S3 (raw/)
              |  ObjectCreated event
              v
  AWS Lambda (aws_lambda/lambda_function.py)
    - Parses CMS header/legend offsets (header=2)
    - Writes clean/cms_ind_qhp_validated.csv
    - Logs row & state counts to CloudWatch
              |
              v
  Local Modular ETL & SQL (src/)
    - src/transform.py  -> cleans markers (*, **, ***, N/A), unpivots denial reasons
    - src/models.py     -> Pydantic schema validation
    - src/kpis.py       -> DuckDB SQL aggregations
              |
              v
  Streamlit Dashboard + Grounded AI Copilot (dashboard/app.py)
    - Interactive State/Issuer/Plan filters & Plotly denial-reason charts
    - Gemini API (gemini-3.5-flash-lite) appeal & documentation assistant

## Pipeline Proof (AWS & Streamlit)

### 1. S3 Bucket Structure (`raw/` & `clean/`)
![S3 Raw and Clean Folders](docs/screenshots/aws01_s3_raw_and_clean.png)

### 2. Automated Clean Output in S3
![S3 Clean Output CSV](docs/screenshots/aws02_clean_output.png)

### 3. AWS Lambda Trigger, Layer & Code
![AWS Lambda Overview](docs/screenshots/aws03_lambda_overview_trigger_layer.jpg)

### 4. CloudWatch Execution Log
![CloudWatch Success Log](docs/screenshots/aws04_cloudwatch_success_log.png)

### 5. Streamlit Analytics Dashboard
![Streamlit Dashboard](docs/screenshots/streamlit01_dashboard.png)

### 6. Grounded AI Policy & Appeal Copilot
![Streamlit AI Copilot](docs/screenshots/streamlit02_dashboard_ai_agent_works.png)