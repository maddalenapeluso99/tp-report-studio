
import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="TP Report Studio",
    page_icon="📊",
    layout="wide"
)

# ---------------------------
# SUPABASE CONNECTION
# ---------------------------

@st.cache_resource
def get_config():
    return (
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

if "supabase_client" not in st.session_state:
    url, key = get_config()
    st.session_state.supabase_client = create_client(url, key)

supabase = st.session_state.supabase_client

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

# ---------------------------
# LOGIN
# ---------------------------

if not st.session_state.authenticated:

    st.title("TP Report Studio")
    st.subheader("AI Transfer Pricing Platform")

    st.write("Sign in to access your workspace.")

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input(
            "Password",
            type="password"
        )

        login_button = st.form_submit_button("Sign in")

    if login_button:
        if not email or not password:
            st.error("Please enter email and password.")
        else:
            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })

                if response.user and response.session:
                    st.session_state.authenticated = True
                    st.session_state.user_email = response.user.email
                    st.session_state.access_token = (
                        response.session.access_token
                    )
                    st.rerun()
                else:
                    st.error("Login failed.")

            except Exception:
                st.error("Login failed. Check your credentials.")

    st.stop()

# ---------------------------
# CHECK AUTHENTICATED USER
# ---------------------------

try:
    token = st.session_state.get("access_token")

    if not token:
        raise ValueError("Missing session token")

    user_response = supabase.auth.get_user(token)

    if not user_response.user:
        raise ValueError("Invalid session")

except Exception:
    st.session_state.authenticated = False
    st.session_state.pop("access_token", None)
    st.session_state.pop("user_email", None)
    st.rerun()

# ---------------------------
# SIDEBAR
# ---------------------------

st.sidebar.title("TP Report Studio")
st.sidebar.caption("AI Transfer Pricing Platform")

st.sidebar.success("Signed in")

st.sidebar.caption(
    st.session_state.get("user_email", "")
)

if st.sidebar.button("Logout"):
    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    for key in [
        "authenticated",
        "user_email",
        "access_token",
        "supabase_client"
    ]:
        st.session_state.pop(key, None)

    st.rerun()

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Template Library", "New Report"]
)

# ---------------------------
# DASHBOARD
# ---------------------------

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

# ---------------------------
# TEMPLATE LIBRARY
# ---------------------------

elif page == "Template Library":

    st.title("Template Library")
    st.write("Manage your Transfer Pricing templates.")

    uploaded_file = st.file_uploader(
        "Select a template",
        type=["docx", "pdf", "xlsx"]
    )

    if uploaded_file is not None:
        st.success(
            f"File selected: {uploaded_file.name}"
        )
        st.caption(
            "Demo only. The file has not been saved."
        )

# ---------------------------
# NEW REPORT
# ---------------------------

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
