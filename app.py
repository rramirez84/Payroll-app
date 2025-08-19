import streamlit as st
import pandas as pd

FEDERAL_TAX_BRACKETS = {
    "single": [(0, 11000, 0.10), (11000, 44725, 0.12), (44725, 95375, 0.22), (95375, 182100, 0.24)],
    "married": [(0, 22000, 0.10), (22000, 89450, 0.12), (89450, 190750, 0.22), (190750, 364200, 0.24)],
    "head": [(0, 15700, 0.10), (15700, 59850, 0.12), (59850, 95350, 0.22), (95350, 182100, 0.24)]
}

SOC_SEC_RATE = 0.062
MEDICARE_RATE = 0.0145
SOC_SEC_WAGE_BASE = 160200

roles = [
    "Salaried Management", "Hourly Management", "Housekeeper",
    "Laundry", "Houseman", "Lobby", "Breakfast", "Front Desk",
    "Driver", "Maintenance"
]

def calculate_fit(gross, status):
    if gross <= 0:
        return 0.0
    brackets = FEDERAL_TAX_BRACKETS.get(status, FEDERAL_TAX_BRACKETS["single"])
    tax = 0.0
    for lower, upper, rate in brackets:
        if gross > lower:
            taxable = min(gross, upper) - lower
            if taxable > 0:
                tax += taxable * rate
    return tax

st.title("💼 Texas Payroll Calculator")

if "employees" not in st.session_state:
    st.session_state.employees = []

with st.form("payroll_form"):
    name = st.text_input("Employee Name")
    role = st.selectbox("Role", roles)
    status = st.selectbox("Filing Status", ["single", "married", "head"])
    pay_type = st.selectbox("Pay Type", ["Hourly", "Salary"])
    hours = st.number_input("Hours Worked", min_value=0.0, step=0.5)
    rate = st.number_input("Hourly Rate ($)", min_value=0.0, step=0.5)
    salary = st.number_input("Salary ($)", min_value=0.0, step=100.0)
    tips = st.number_input("Tips ($)", min_value=0.0, step=0.5)
    bonuses = st.number_input("Bonuses ($)", min_value=0.0, step=0.5)
    incentives = st.number_input("Incentives ($)", min_value=0.0, step=0.5)
    add_btn = st.form_submit_button("Add Employee")
    if add_btn and name:
        st.session_state.employees.append({
            "Name": name,
            "Role": role,
            "Status": status,
            "Pay Type": pay_type,
            "Hours": hours,
            "Rate": rate,
            "Salary": salary,
            "Tips": tips,
            "Bonuses": bonuses,
            "Incentives": incentives
        })

if st.session_state.employees:
    df = pd.DataFrame(st.session_state.employees)
    if "Pay Type" not in df.columns:
        df["Pay Type"] = "Hourly"

    df["Overtime Hours"] = df.apply(lambda r: max(0.0, r["Hours"] - 40.0) if r["Pay Type"] == "Hourly" else 0.0, axis=1)
    df["Regular Hours"] = df.apply(lambda r: (min(40.0, r["Hours"])) if r["Pay Type"] == "Hourly" else 0.0, axis=1)
    df["Regular Pay"] = df.apply(lambda r: r["Regular Hours"] * r["Rate"] if r["Pay Type"] == "Hourly" else 0.0, axis=1)
    df["Overtime Pay"] = df.apply(lambda r: r["Overtime Hours"] * r["Rate"] * 1.5 if r["Pay Type"] == "Hourly" else 0.0, axis=1)
    df["Base Pay"] = df.apply(lambda r: r["Regular Pay"] + r["Overtime Pay"] if r["Pay Type"] == "Hourly" else r["Salary"], axis=1)
    df["Gross Pay"] = df["Base Pay"] + df["Tips"] + df["Bonuses"] + df["Incentives"]

    df["FIT"] = df.apply(lambda x: calculate_fit(x["Gross Pay"], x["Status"]), axis=1)
    df["SS"] = df["Gross Pay"].apply(lambda g: min(g, SOC_SEC_WAGE_BASE) * SOC_SEC_RATE)
    df["Medicare"] = df["Gross Pay"] * MEDICARE_RATE
    df["Net Pay"] = df["Gross Pay"] - df["FIT"] - df["SS"] - df["Medicare"]

    st.subheader("📊 Payroll Results")
    st.dataframe(df)

    total_hours = df["Hours"].sum()
    summary = df.groupby("Role")["Hours"].sum().reset_index()
    summary["% of Total Hours"] = (summary["Hours"] / total_hours * 100).round(2) if total_hours > 0 else 0.0

    st.subheader("📈 Summary by Role")
    st.dataframe(summary)

    import io
    from openpyxl import Workbook
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Payroll Detail", index=False)
        summary.to_excel(writer, sheet_name="Summary", index=False)
    st.download_button("📥 Download Excel Report", data=output.getvalue(), file_name="payroll.xlsx")
