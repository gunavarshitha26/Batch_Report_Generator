import argparse
from report_service import StudentReport


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--input", required=True,
                        help="Input folder path")
    parser.add_argument("--output", required=True,
                        help="Output folder path")

    args = parser.parse_args()

    report_service = StudentReport(
        args.input,
        args.output
    )

    report = report_service.generate_report()
    report_service.save_outputs(report)


if __name__ == "__main__":
    main()