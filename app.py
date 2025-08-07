import streamlit as st
import pandas as pd
from ui import set_page_style, upload_section, display_results


# ฟังก์ชันดึงข้อมูลผู้สมัครจาก Daily Report
def extract_candidates(reports):
    all_candidates = []
    for filename, df in reports.items():
        # ตัด prefix/suffix ของชื่อไฟล์เพื่อหาชื่อ Team member
        name_part = filename.replace('Daily_report_', '').replace('.xls', '').replace('.xlsx', '')
        parts = name_part.split('_')
        team_leader = ' '.join(parts[1:]) if len(parts) >= 2 else "Unknown"

        # วนลูปในแต่ละแถวของไฟล์ Excel แล้วเก็บข้อมูลผู้สมัคร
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
    
    # รวมเป็น DataFrame
    df_all = pd.DataFrame(all_candidates)
    # แยกผู้ผ่าน (Pass) และไม่ผ่าน (Fail)
    df_pass = df_all[df_all['Status'] == 'Pass']
    df_fail = df_all[df_all['Status'] == 'Fail']
    return df_all, df_pass, df_fail



# ฟังก์ชันจับคู่พนักงานใหม่กับข้อมูลผู้ผ่านสัมภาษณ์
def match_new_employees(df_pass, df_new):
    # ทำความสะอาดชื่อพนักงานและผู้สมัคร (ตัดช่องว่าง)
    df_new['Employee Name'] = df_new['Employee Name'].astype(str).str.strip()
    df_pass['Candidate_Name'] = df_pass['Candidate_Name'].astype(str).str.strip()

    # รวมตารางพนักงานใหม่กับผู้ผ่านสัมภาษณ์ โดยใช้ชื่อและ Role เป็น key
    merged = pd.merge(
        df_new,
        df_pass[['Candidate_Name', 'Role', 'TeamMember']],
        left_on=['Employee Name', 'Role'],
        right_on=['Candidate_Name', 'Role'],
        how='left' 
    )

    # เลือกเฉพาะคอลัมน์ที่ต้องการสำหรับ dashboard
    dashboard = merged.loc[:, ['Employee Name', 'Join Date', 'Role', 'TeamMember']].copy()
    dashboard = dashboard.rename(columns={'TeamMember': 'Team Member'})  
    return dashboard


# ส่วนหลักของแอป Streamlit
set_page_style()  # ตั้งค่าธีมและสีพื้นหลังของแอป (จาก ui.py)
uploaded_daily, uploaded_new = upload_section() 

# อัปโหลดไฟล์ครบทั้ง Daily Report และ New Employee
if uploaded_daily and uploaded_new:
    # อ่านไฟล์ Daily Report หลายไฟล์เก็บเป็น dictionary
    reports = {}
    for file in uploaded_daily:
        df = pd.read_excel(file)
        reports[file.name] = df
    df_new = pd.read_excel(uploaded_new)
    # ดึงข้อมูลผู้สมัครทั้งหมดและแยกผู้ผ่าน/ไม่ผ่าน
    all_data, passed_data, failed_data = extract_candidates(reports)
    # จับคู่พนักงานใหม่กับข้อมูลผู้ผ่านสัมภาษณ์
    dashboard = match_new_employees(passed_data, df_new)

    # แสดงผลตารางและ dashboard (จาก ui.py)
    display_results(passed_data, df_new, dashboard)

    
    
    # บันทึกไฟล์ Dashboard และสร้างปุ่มดาวน์โหลด
    output_file = "Dashboard_Output.xlsx"
    dashboard.to_excel(output_file, index=False)  # บันทึกเป็น Excel
    with open(output_file, "rb") as f:
        st.download_button(
            label="ดาวน์โหลด Dashboard_Output.xlsx",  # ปุ่มดาวน์โหลด
            data=f,
            file_name=output_file,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
