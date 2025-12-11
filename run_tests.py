#!/usr/bin/env python3
"""
Test runner for the Interview Assistant project.
Runs all tests and updates the insights.md file with the results.
"""
import sys
import pytest
import json
from pathlib import Path
from datetime import datetime

# Project directories
ROOT_DIR = Path(__file__).parent
INSIGHTS_FILE = ROOT_DIR / "insights.md"
TEST_DIR = ROOT_DIR / "tests"

def run_tests():
    """Run all tests and return the results."""
    # Run pytest and capture the results
    test_results = {
        "timestamp": datetime.utcnow().isoformat(),
        "total": 0,
        "passed": 0,
        "failed": 0,
        "skipped": 0,
        "errors": 0,
        "test_results": {}
    }
    
    class TestReportPlugin:
        def __init__(self):
            self.report = test_results
            
        def pytest_runtest_logreport(self, report):
            if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
                test_name = report.nodeid.split("::")[-1]
                test_file = report.nodeid.split("::")[0]
                
                if test_file not in self.report["test_results"]:
                    self.report["test_results"][test_file] = []
                    
                self.report["test_results"][test_file].append({
                    "name": test_name,
                    "outcome": report.outcome,
                    "duration": report.duration,
                    "when": report.when,
                    "message": getattr(report, "longreprtext", "")
                })
                
                # Update counters
                if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
                    self.report[report.outcome] += 1
                    if report.outcome != "skipped":
                        self.report["total"] += 1
    
    # Create and configure the test runner
    plugin = TestReportPlugin()
    args = [
        str(TEST_DIR),
        "-v",
        "--tb=short",
    ]
    
    if '--no-cov' not in sys.argv:
        args.extend(["--cov=interview_assistant", "--cov-report=term-missing"])
    
    # Run the tests
    exit_code = pytest.main(args, plugins=[plugin])
    
    # Update the test results with the exit code
    test_results["exit_code"] = exit_code
    
    return test_results

def update_insights(test_results):
    """Update the insights.md file with test results."""
    # Read the current insights
    if INSIGHTS_FILE.exists():
        with open(INSIGHTS_FILE, 'r') as f:
            content = f.read()
    else:
        content = ""
    
    # Create a test results section
    test_section = f"## Test Results - {test_results['timestamp']}\n\n"
    test_section += f"- **Total Tests:** {test_results['total']}\n"
    test_section += f"- **Passed:** {test_results['passed']}\n"
    test_section += f"- **Failed:** {test_results['failed']}\n"
    test_section += f"- **Skipped:** {test_results['skipped']}\n"
    test_section += f"- **Errors:** {test_results['errors']}\n\n"
    
    # Add detailed test results
    test_section += "### Detailed Results\n\n"
    for test_file, results in test_results["test_results"].items():
        test_section += f"#### {test_file}\n"
        for result in results:
            status_emoji = {
                "passed": "✅",
                "failed": "❌",
                "skipped": "⏩",
                "error": "❗"
            }.get(result["outcome"], "❓")
            
            test_section += f"- {status_emoji} {result['name']} ({result['duration']:.2f}s)\n"
            
            if result["outcome"] in ["failed", "error"] and result["message"]:
                test_section += f"  ```\n  {result['message']}\n  ```\n"
        test_section += "\n"
    
    # Update or create the test results section
    if "## Test Results" in content:
        # Replace existing test results
        parts = content.split("## Test Results", 1)
        new_content = parts[0] + test_section
    else:
        # Add new test results at the end
        new_content = content.rstrip() + "\n\n" + test_section
    
    # Write the updated content
    with open(INSIGHTS_FILE, 'w') as f:
        f.write(new_content)
    
    return exit_code

if __name__ == "__main__":
    print("Running tests...")
    results = run_tests()
    update_insights(results)
    
    # Exit with the appropriate status code
    sys.exit(results.get("exit_code", 1))
