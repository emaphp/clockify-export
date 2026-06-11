import argparse

from exporter import export_xlsx
from parser import parse_pdf


def main():
    ap = argparse.ArgumentParser(description="Parse Clockify PDF reports")
    ap.add_argument("pdf_file", help="Path to the Clockify PDF report")
    ap.add_argument("--xlsx", metavar="OUTPUT", help="Export to XLSX file")
    args = ap.parse_args()

    report = parse_pdf(args.pdf_file)

    if args.xlsx:
        export_xlsx(report, args.xlsx)
        print(f"Exported to {args.xlsx}")
        return

    s = report.summary
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"  Date Range: {s.date_range}")
    print(f"  Total:      {s.total}")
    print(f"  Billable:   {s.billable}")
    print(f"  Amount:     {s.amount}")
    print()

    print("=" * 60)
    print("PROJECTS")
    print("=" * 60)
    for p in report.projects:
        print(f"  {p.name:<50} {p.duration:>10}  {p.percentage:>8}")
    print()

    print("=" * 60)
    print("DESCRIPTIONS")
    print("=" * 60)
    for d in report.descriptions:
        print(f"  {d.name:<50} {d.duration:>10}  {d.percentage:>8}")
    print()

    print("=" * 60)
    print("DETAILED LIST")
    print("=" * 60)
    for item in report.detailed_list:
        if item.is_project:
            print(f"  {item.name:<50} {item.duration:>10}  {item.amount:>10}")
        else:
            print(f"    {item.name:<48} {item.duration:>10}  {item.amount:>10}")


if __name__ == "__main__":
    main()
