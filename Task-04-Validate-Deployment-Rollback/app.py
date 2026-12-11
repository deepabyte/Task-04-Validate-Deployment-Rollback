
import csv
import os
import shutil
from datetime import datetime

INPUT_FILE = "input/practice-data.csv"
OUTPUT_DIR = "output"
LOG_DIR = "logs"

DEPLOYED_FILE = OUTPUT_DIR + "/deployed-data.csv"
BACKUP_FILE = OUTPUT_DIR + "/previous-version-backup.csv"
CANDIDATE_FILE = OUTPUT_DIR + "/candidate-deployment.csv"

REQUIRED_FIELDS = [
    "run_id",
    "stage",
    "status",
    "duration_seconds",
    "version"
]

ALLOWED_STAGES = ["received", "processing", "shipped", "complete"]
ALLOWED_STATUSES = ["pending", "open", "closed"]
ALLOWED_VERSIONS = [f"Version {i}" for i in range(1, 6)]


def log(message):
    os.makedirs(LOG_DIR, exist_ok=True)

    with open(LOG_DIR + "/deployment.log", "a") as file:
        file.write(
            f"{datetime.now()} - {message}\n"
        )

    print(message)


def read_csv(filename):
    with open(filename, "r", newline="") as file:
        return list(csv.DictReader(file))


def write_csv(filename, rows):
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=REQUIRED_FIELDS
        )
        writer.writeheader()
        writer.writerows(rows)


def validate(rows):
    if not rows:
        return False, "Input is empty"

    seen_ids = set()

    for row in rows:
        if any(not row.get(field) for field in REQUIRED_FIELDS):
            return False, "Missing required field"

        if row["run_id"] in seen_ids:
            return False, "Duplicate run_id"

        seen_ids.add(row["run_id"])

        if row["stage"] not in ALLOWED_STAGES:
            return False, "Invalid stage"

        if row["status"] not in ALLOWED_STATUSES:
            return False, "Invalid status"

        if row["version"] not in ALLOWED_VERSIONS:
            return False, "Invalid version"

        try:
            duration = int(row["duration_seconds"])
            if duration < 0:
                return False, "Duration cannot be negative"
        except ValueError:
            return False, "Duration must be a number"

    return True, "All validation checks passed"


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(LOG_DIR, exist_ok=True)

    # Start deployment
    log("Deployment validation started")

    original_rows = read_csv(INPUT_FILE)

    # TEST 1: Normal input
    valid, message = validate(original_rows)

    if valid:
        write_csv(DEPLOYED_FILE, original_rows)
        shutil.copy2(DEPLOYED_FILE, BACKUP_FILE)
        log("T01: Normal input - PASSED")
    else:
        log("T01: Normal input - FAILED: " + message)
        return

    results = [
        {
            "test_id": "T01",
            "test_case": "Normal input",
            "expected": "Deployment successful",
            "observed": message,
            "pass_fail": "PASS",
            "evidence": "output/deployed-data.csv"
        }
    ]

    # TEST 2: Empty input
    valid, message = validate([])

    results.append({
        "test_id": "T02",
        "test_case": "Missing or empty input",
        "expected": "Deployment rejected",
        "observed": message,
        "pass_fail": "PASS" if not valid else "FAIL",
        "evidence": "logs/deployment.log"
    })

    log("T02: Empty input - " + ("REJECTED" if not valid else "ACCEPTED"))

    # TEST 3: Constraint violation
    candidate_rows = [row.copy() for row in original_rows]
    candidate_rows[0]["duration_seconds"] = "-5"

    write_csv(CANDIDATE_FILE, candidate_rows)

    valid, message = validate(candidate_rows)

    results.append({
        "test_id": "T03",
        "test_case": "Constraint violation",
        "expected": "Deployment rejected and rollback completed",
        "observed": message,
        "pass_fail": "PASS" if not valid else "FAIL",
        "evidence": "logs/rollback.log"
    })

    if not valid:
        log("T03: Invalid deployment detected: " + message)

        # Rollback to previous working version
        shutil.copy2(BACKUP_FILE, DEPLOYED_FILE)

        restored_rows = read_csv(DEPLOYED_FILE)
        rollback_success = restored_rows == original_rows

        with open(LOG_DIR + "/rollback.log", "a") as file:
            file.write(
                f"{datetime.now()} - Invalid deployment rejected\n"
            )
            file.write(
                f"{datetime.now()} - Previous version restored\n"
            )
            file.write(
                f"{datetime.now()} - Rollback verification: "
                f"{rollback_success}\n"
            )

        log("Rollback completed successfully" if rollback_success
            else "Rollback verification failed")

    else:
        log("T03: Constraint violation was not detected")

    # Save validation results
    with open(OUTPUT_DIR + "/validation-results.csv",
              "w", newline="") as file:

        fields = [
            "test_id",
            "test_case",
            "expected",
            "observed",
            "pass_fail",
            "evidence"
        ]

        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)

    log("Validation results saved")
    log("Deployment and rollback process finished")


if __name__ == "__main__":
    main()
