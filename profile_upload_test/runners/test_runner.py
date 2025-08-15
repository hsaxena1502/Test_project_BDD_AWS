import os
import sys
import argparse
from behave import __main__ as behave_main

def run_tests(tags=None, browser="chrome", headless=False, output_dir="reports"):
    os.makedirs(output_dir, exist_ok=True)

    cmd = [
        "--format", "pretty",
        "--format", "junit",
        "--junit-directory", output_dir,
        "--no-capture",
        "--no-capture-stderr",
    ]

    if tags:
        cmd.extend(["--tags", tags])

    os.environ["BROWSER"] = browser
    if headless:
        os.environ["HEADLESS"] = "true"

    return behave_main.main(cmd)

def parse_args():
    parser = argparse.ArgumentParser(description='Run BDD tests for profile upload functionality')
    parser.add_argument('--tags', type=str, help='Comma-separated list of tags to run')
    parser.add_argument('--browser', type=str, default='chrome', help='Browser to use (default: chrome)')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--output-dir', type=str, default='reports', help='Directory to store test reports')
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_args()
    sys.exit(run_tests(
        tags=args.tags,
        browser=args.browser,
        headless=args.headless,
        output_dir=args.output_dir  # ✅ FIXED HERE
    ))
