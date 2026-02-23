import pandas as pd
import json
import os


class StudentReport:

    def __init__(self, input_path, output_path):
        self.input_path = input_path
        self.output_path = output_path

    def load_data(self):
        try:
            students_file = os.path.join(self.input_path, "students.csv")
            attendance_file = os.path.join(self.input_path, "attendance.csv")

            if not os.path.exists(students_file):
                raise FileNotFoundError("students.csv not found")

            if not os.path.exists(attendance_file):
                raise FileNotFoundError("attendance.csv not found")

            students = pd.read_csv(students_file)
            attendance = pd.read_csv(attendance_file)

            return students, attendance

        except Exception as e:
            print(f"❌ Error: {e}")
            exit()

    def clean_data(self, students, attendance):

        students = students.drop_duplicates()
        attendance = attendance.drop_duplicates()

        students["marks"] = pd.to_numeric(
            students["marks"], errors="coerce"
        )

        students["marks"].fillna(0, inplace=True)

        attendance["totalClasses"] = pd.to_numeric(
            attendance["totalClasses"], errors="coerce"
        )
        attendance["attendedClasses"] = pd.to_numeric(
            attendance["attendedClasses"], errors="coerce"
        )

        attendance.fillna(0, inplace=True)

        return students, attendance

    def generate_report(self):

        students, attendance = self.load_data()
        students, attendance = self.clean_data(students, attendance)

        df = pd.merge(students, attendance, on="studentId")

        df["attendancePercent"] = (
            df["attendedClasses"] / df["totalClasses"] * 100
        ).round(2)

        df["avgMarks"] = df["marks"]

        df["status"] = df["avgMarks"].apply(
            lambda x: "PASS" if x >= 50 else "FAIL"
        )

        report = df[
            ["studentId", "name", "attendancePercent", "avgMarks", "status"]
        ]

        return report

    def save_outputs(self, report):

        os.makedirs(self.output_path, exist_ok=True)

        report_file = os.path.join(self.output_path, "report.csv")
        summary_file = os.path.join(self.output_path, "summary.json")

        report.to_csv(report_file, index=False)

        summary = {
            "totalStudents": len(report),
            "avgAttendance": round(report["attendancePercent"].mean(), 2),
            "avgMarks": round(report["avgMarks"].mean(), 2),
            "passCount": int((report["status"] == "PASS").sum()),
            "failCount": int((report["status"] == "FAIL").sum()),
            "top3Students": report.sort_values(
                by="avgMarks", ascending=False
            )["name"].head(3).tolist(),
        }

        with open(summary_file, "w") as f:
            json.dump(summary, f, indent=4)

        print(" Report Generated Successfully!")