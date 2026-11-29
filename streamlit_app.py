
import streamlit as st

st.set_page_config(
    page_title="TP Report Studio",
    page_icon="📊",
    layout="wide"
)

st.sidebar.title("TP Report Studio")
st.sidebar.caption("AI Transfer Pricing Platform")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Template Library", "New Report"]
)

if page == "Dashboard":
    st.title("TP Report Studio")
    st.subheader("Transfer Pricing Documentation Platform")

    st.write(
        "Welcome to your AI-powered Transfer Pricing workspace."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Available Templates", "0")
    col2.metric("Generated Reports", "0")
    col3.metric("Active Projects", "0")

    st.info("Your platform is ready for configuration.")

elif page == "Template Library":
    st.title("Template Library")
    st.write("Manage your Transfer Pricing templates.")

    uploaded_file = st.file_uploader(
        "Select a template",
        type=["docx", "pdf", "xlsx"]
    )

    if uploaded_file is not None:
        st.success(f"File selected: {uploaded_file.name}")
        st.caption("Demo: the file has not been permanently saved.")

elif page == "New Report":
    st.title("Generate a Transfer Pricing Report")

    company = st.text_input("Company Name")

    country = st.selectbox(
        "Country",
        ["Italy", "Germany", "France", "Other"]
    )

    year = st.selectbox(
        "Fiscal Year",
        ["2026", "2025", "2024"]
    )

    report_type = st.selectbox(
        "Report Type",
        ["Local File", "Master File", "Benchmarking Analysis"]
    )

    if st.button("Create Report"):
        if company.strip():
            st.info(
                f"Demo project: {report_type} | "
                f"{company} | {country} | FY {year}"
            )
            st.warning(
                "AI report generation is not connected yet."
            )
        else:
            st.error("Please enter a company name.")



# SUPABASE CONNECTION TEST

import urllib.request
import urllib.error

st.sidebar.divider()
st.sidebar.subheader("Database Connection")

if st.sidebar.button("Test Supabase Connection"):
    try:
        supabase_url = st.secrets["SUPABASE_URL"].rstrip("/")
        supabase_key = st.secrets["SUPABASE_KEY"]

        request = urllib.request.Request(
            f"{supabase_url}/auth/v1/health",
            headers={"apikey": supabase_key}
        )

        with urllib.request.urlopen(request, timeout=10) as response:
            if response.status == 200:
                st.sidebar.success("Supabase service reachable!")
            else:
                st.sidebar.warning("Unexpected service response.")

    except KeyError:
        st.sidebar.error("Supabase configuration missing.")

    except urllib.error.HTTPError as error:
        st.sidebar.error(
            f"Supabase returned HTTP {error.code}."
        )

    except urllib.error.URLError:
        st.sidebar.error("Cannot reach Supabase.")

    except Exception:
        st.sidebar.error("Connection test failed.")
