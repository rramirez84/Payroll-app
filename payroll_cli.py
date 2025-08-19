import pandas as pd

def get_float(prompt, default=0.0):
    while True:
        s = input(prompt).strip()
        if s == "" and default is not None:
            return float(default)
        try:
            return float(s)
        except ValueError:
            print("Enter a number.")

def get_choice(prompt, choices, default=None):
    while True:
        s = input(prompt).strip()
        if s == "" and default is not None:
            return default
        if s in choices:
            return s
        print(f"Choose one of {choices}")

def federal_income_tax(gross, status):
    if gross <= 0:
        return 0.0
    brackets = {
        'Single': [(0, 11000, 0.10), (11000, 44725, 0.12), (44725, 95375, 0.22), (95375, 182100, 0.24)],
        'Married': [(0, 22000, 0.10), (22000, 89450, 0.12), (89450, 190750, 0.22), (190750, 364200, 0.24)],
        'HOH': [(0, 15700, 0.10), (15700, 59850, 0.12), (59850, 95350, 0.22), (95350, 182100, 0.24)]
    }
    tax = 0.0
    for lower, upper, rate in brackets[status]:
        if gross > lower:
            taxable = min(gross, upper) - lower
            if taxable > 0:
                tax += taxable * rate
    return tax

def main():
    SOC_SEC_RATE = 0.062
    MEDICARE_RATE = 0.0145
    SOC_SEC_WAGE_BASE = 160200

    rows = []
    print("Enter employees (leave name blank to finish)\n")
    while True:
        name = input("Name: ").strip()
        if name == "":
            break
        pay_type = get_choice("Pay Type (Hourly/Salary): ", ["Hourly", "Salary"], default="Hourly")
        hours = get_float("Total Hours Worked: ", 0.0)
        rate = 0.0
        salary = 0.0
        if pay_type == "Hourly":
            rate = get_float("Hourly Rate ($): ", 0.0)
        else:
            salary = get_float("Salary ($): ", 0.0)
        tips = get_float("Tips ($): ", 0.0)
        bonuses = get_float("Bonuses ($): ", 0.0)
        incentives = get_float("Incentives ($): ", 0.0)
        status = get_choice("Filing Status (Single/Married/HOH): ", ["Single", "Married", "HOH"], default="Single")

        ot_hours = max(0.0, hours - 40.0) if pay_type == "Hourly" else 0.0
        reg_hours = min(40.0, hours) if pay_type == "Hourly" else 0.0
        reg_pay = reg_hours * rate if pay_type == "Hourly" else 0.0
        ot_pay = ot_hours * rate * 1.5 if pay_type == "Hourly" else 0.0
        base_pay = reg_pay + ot_pay if pay_type == "Hourly" else salary
        gross = base_pay + tips + bonuses + incentives

        fit = federal_income_tax(gross, status)
        ss = min(gross, SOC_SEC_WAGE_BASE) * SOC_SEC_RATE if gross > 0 else 0.0
        medicare = max(gross, 0.0) * MEDICARE_RATE
        net = gross - (fit + ss + medicare)

        rows.append({
            "Name": name,
            "Pay Type": pay_type,
            "Hours": hours,
            "Rate": rate,
            "Salary": salary,
            "Tips": tips,
            "Bonuses": bonuses,
            "Incentives": incentives,
            "Overtime Hours": ot_hours,
            "Gross Pay": gross,
            "FIT": fit,
            "SS": ss,
            "Medicare": medicare,
            "Net Pay": net
        })

    if not rows:
        print("No employees entered.")
        return

    df = pd.DataFrame(rows)
    print("\nPayroll Summary:\n")
    print(df.to_string(index=False, formatters={c: (lambda x: f"{x:.2f}") for c in df.columns if df[c].dtype != 'O'}))

    save = get_choice("\nSave to payroll.csv? (y/n): ", ["y", "n"], default="y")
    if save == "y":
        df.to_csv("payroll.csv", index=False)
        print("Saved payroll.csv")


if __name__ == "__main__":
    main()
