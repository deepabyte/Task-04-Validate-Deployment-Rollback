# Task 04 – Validate Deployment and Rollback

## Project Overview
This project demonstrates deployment validation and rollback using Python and CSV files.

## Technologies Used
- Python
- CSV
- File Handling
- Data Validation

## Project Structure
```text
Task-04-Validate-Deployment-Rollback/
├── input/
├── output/
├── logs/
├── app.py
└── README.md
```

## Validation Test Cases

| Test ID | Test Case | Expected Result |
|---|---|---|
| T01 | Normal Input | Deployment Accepted |
| T02 | Empty Input | Deployment Rejected |
| T03 | Constraint Violation | Deployment Rejected and Rollback |

## Rollback Process
1. Validate the input data.
2. Create a backup of the working deployment.
3. Detect invalid deployment data.
4. Restore the previous working version.
5. Verify the restored data.

## How to Run

```bash
python app.py
```

## Output Files
- deployed-data.csv
- previous-version-backup.csv
- candidate-deployment.csv
- validation-results.csv

## Log Files
- deployment.log
- rollback.log

## Conclusion
The project demonstrates deployment validation, error detection, backup management, and rollback verification using Python.