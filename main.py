import json
from dotenv import load_dotenv
load_dotenv()

from workflow import app
from logger import ensure_log_directory, initialize_log_file, log_message


def main():
    ensure_log_directory()
    log_file_path = initialize_log_file()
    log_message(log_file_path, "Main", "Application started.")

    portfolio = ["RELIANCE", "TCS", "NAZARA"]
    print(f"Analyzing portfolio: {', '.join(portfolio)}")
    log_message(log_file_path, "Main", f"Analyzing portfolio: {', '.join(portfolio)}")

    output = app.invoke({"tickers": portfolio, "log_file_path": log_file_path})

    print("\nDAILY SENTIMENT ANALYSIS")
    for report in output["final_report"]:
        print(report)

    log_message(log_file_path, "Main", "DAILY SENTIMENT ANALYSIS completed.")
    log_message(log_file_path, "Main", f"Final Report:\n{json.dumps([r.model_dump() for r in output['final_report']], indent=2)}")
    log_message(log_file_path, "Main", "Application finished.")


if __name__ == "__main__":
    main()
