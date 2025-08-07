import streamlit as st

# -------------------------------
# ฟังก์ชันตั้งค่าสไตล์ของหน้าเว็บ (พื้นหลังและสีหัวข้อ)
# -------------------------------
def set_page_style():
    st.markdown(
        """
        <style>
        /* เปลี่ยนสีพื้นหลังของเนื้อหาหลักทั้งหมด */
        [data-testid="stAppViewContainer"] {
            background-color: #E6F2FF;  /* ฟ้าอ่อน */
        }
        /* เปลี่ยนสีพื้นหลังของ sidebar */
        [data-testid="stSidebar"] {
            background-color: #B3D9FF;  /* ฟ้าเข้มกว่า */
        }
        /* เปลี่ยนสีข้อความหัวข้อ h1, h2, h3 */
        h1, h2, h3 {
            color: #004080;  /* ฟ้าเข้ม */
        }
        </style>
        """,
        unsafe_allow_html=True  # อนุญาตให้ใส่ HTML/CSS ได้โดยไม่ถูก sanitize
    )

# -------------------------------
# ฟังก์ชันสร้างส่วน UI สำหรับอัปโหลดไฟล์ 2 ชุด
# -------------------------------
def upload_section(): 
    st.title(" Dashboard จับคู่พนักงานใหม่กับผู้ผ่านสัมภาษณ์")
    st.markdown("---")

    #แบ่งหน้าจอครึ่งซ้ายและขวา
    col1, col2 = st.columns(2)

    # คอลัมน์ซ้าย: อัปโหลดไฟล์ Daily Report
    with col1:
        uploaded_daily = st.file_uploader(
            " อัปโหลดไฟล์ Daily Report (เลือกหลายไฟล์)", 
            type=['xls', 'xlsx'],        
            accept_multiple_files=True 
        )
    # คอลัมน์ขวา: อัปโหลดไฟล์ New Employee
    with col2:
        uploaded_new = st.file_uploader(
            "👤 อัปโหลดไฟล์ New Employee", 
            type=['xls', 'xlsx']       
        )

    return uploaded_daily, uploaded_new


# -------------------------------
# ฟังก์ชันแสดงผลลัพธ์: ตารางผู้ผ่านสัมภาษณ์, พนักงานใหม่ และ Dashboard
# -------------------------------
def display_results(passed_data, df_new, dashboard):
    with st.expander("ดูข้อมูลผู้สมัครที่ผ่านสัมภาษณ์"):
        st.dataframe(passed_data, use_container_width=True)
    with st.expander("ดูข้อมูลพนักงานใหม่"):
        st.dataframe(df_new, use_container_width=True)
    st.subheader(" Dashboard")
    st.dataframe(dashboard, use_container_width=True)
    st.info(f"จำนวนผู้ผ่านสัมภาษณ์: {len(passed_data)} คน")
    st.info(f"จำนวนพนักงานใหม่: {len(df_new)} คน")
