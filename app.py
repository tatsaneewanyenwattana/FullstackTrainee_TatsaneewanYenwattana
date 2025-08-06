import streamlit as st
import pandas as pd

# -------------------------------
# ฟังก์ชันดึงข้อมูลผู้สมัครจาก Daily Report
# -------------------------------
def extract_candidates(reports):
    all_candidates = []
    for filename, df in reports.items():
        name_part = filename.replace('Daily_report_', '').replace('.xls', '').replace('.xlsx', '')
        parts = name_part.split('_')
        team_leader = ' '.join(parts[1:]) if len(parts) >= 2 else "Unknown"

        for _, row in df.iterrows():
            candidate = {
                'TeamMember': team_leader,
                'Candidate_Name': str(row.get('Candidate Name', '')).strip(),
                'Role': str(row.get('Role', '')).strip(),
                'Interview': row.get('Interview', ''),
                'Status': row.get('Status', ''),
                'Date': row.get('Date', ''),
                'Remark': row.get('Remark', '')
            }
            all_candidates.append(candidate)
    df_all = pd.DataFrame(all_candidates)
    df_pass = df_all[df_all['Status'] == 'Pass']
    df_fail = df_all[df_all['Status'] == 'Fail']
    return df_all, df_pass, df_fail

# -------------------------------
# ฟังก์ชันจับคู่พนักงานใหม่กับข้อมูลผู้ผ่านสัมภาษณ์
# -------------------------------
def match_new_employees(df_pass, df_new):
    df_new['Employee Name'] = df_new['Employee Name'].astype(str).str.strip()
    df_pass['Candidate_Name'] = df_pass['Candidate_Name'].astype(str).str.strip()

    merged = pd.merge(
        df_new,
        df_pass[['Candidate_Name', 'Role', 'TeamMember']],
        left_on=['Employee Name', 'Role'],
        right_on=['Candidate_Name', 'Role'],
        how='left'
    )

    dashboard = merged.loc[:, ['Employee Name', 'Join Date', 'Role', 'TeamMember']].copy()
    dashboard = dashboard.rename(columns={'TeamMember': 'Team Member'})
    return dashboard

# -------------------------------
# ส่วนหลักของแอป
# -------------------------------
st.title("Dashboard จับคู่พนักงานใหม่กับผู้ผ่านสัมภาษณ์")

# อัปโหลดไฟล์ Daily Report
uploaded_daily = st.file_uploader(
    "อัปโหลดไฟล์ Daily Report (เลือกหลายไฟล์)", 
    type=['xls', 'xlsx'], 
    accept_multiple_files=True
)

# อัปโหลดไฟล์ New Employee
uploaded_new = st.file_uploader(
    "อัปโหลดไฟล์ New Employee", 
    type=['xls', 'xlsx']
)

if uploaded_daily and uploaded_new:
    reports = {}
    for file in uploaded_daily:
        df = pd.read_excel(file)
        reports[file.name] = df

    df_new = pd.read_excel(uploaded_new)
    all_data, passed_data, failed_data = extract_candidates(reports)
    dashboard = match_new_employees(passed_data, df_new)

    st.subheader("ตารางผู้สมัครที่ผ่านสัมภาษณ์")
    st.dataframe(passed_data)

    st.subheader("ตารางพนักงานใหม่")
    st.dataframe(df_new)

    st.subheader("Dashboard")
    st.dataframe(dashboard)

    # บันทึกผลลัพธ์เป็นไฟล์ Excel และสร้างปุ่มดาวน์โหลด
    output_file = "Dashboard_Output.xlsx"
    dashboard.to_excel(output_file, index=False)
    with open(output_file, "rb") as f:
        st.download_button(
            label="ดาวน์โหลด Dashboard_Output.xlsx",
            data=f,
            file_name=output_file,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
