import json

def save_report(success, failed):
    report = {
        "success_count": len(success),
        "failed_count": len(failed),
        "failed_ids": failed
    }
    with open("report.json", "w") as f:
        json.dump(report, f, indent=4)
