
import streamlit as st
from supabase import create_client
from uuid import uuid4
from pathlib import Path

st.set_page_config(
    page_title="TP Report Studio",
    page_icon="📊",
    layout="wide"
)

# ---------------------------
# CONFIGURATION
# ---------------------------

BUCKET_NAME = "tp-templates"
TABLE_NAME = "tp_templates"

MIME_TYPES = {
    ".pdf": "application/pdf",
    ".docx": (
        "application/vnd.openxmlformats-"
        "officedocument.wordprocessingml.document"
    ),
    ".xlsx": (
        "application/vnd.openxmlformats-"
        "officedocument.spreadsheetml.sheet"
    )
}

MAX_FILE_SIZE = 6 * 1024 * 1024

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


def clear_session():
    for key in [
        "authenticated",
        "user_email",
        "access_token",
        "supabase_client",
        "upload_success"
    ]:
        st.session_state.pop(key, None)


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
    session = supabase.auth.get_session()

    if not session:
        raise ValueError("Missing session")

    user_response = supabase.auth.get_user(
        session.access_token
    )

    if not user_response.user:
        raise ValueError("Invalid session")

except Exception:
    clear_session()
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

    clear_session()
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

    template_count = "N/A"

    try:
        response = (
            supabase.table(TABLE_NAME)
            .select("id", count="exact")
            .limit(1)
            .execute()
        )

        template_count = response.count

    except Exception:
        st.error("Unable to access the template database.")

    col1, col2, col3 = st.columns(3)

    col1.metric("Available Templates", template_count)
    col2.metric("Generated Reports", "0")
    col3.metric("Active Projects", "0")

    st.info("Technical configuration and testing in progress.")

# ---------------------------
# TEMPLATE LIBRARY
# ---------------------------

elif page == "Template Library":

    st.title("Template Library")
    st.write("Manage your Transfer Pricing templates.")

    st.warning(
        "Testing environment. Upload fictional documents only."
    )

    if st.session_state.pop("upload_success", False):
        st.success("Template saved successfully.")

    # READ DATABASE

    database_available = False
    templates = []

    try:
        response = (
            supabase.table(TABLE_NAME)
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        templates = response.data or []
        database_available = True

    except Exception:
        st.error("Unable to read the template database.")

    # UPLOAD SECTION

    st.subheader("Upload Template")

    with st.form("upload_template_form"):

        uploaded_file = st.file_uploader(
            "Select a template",
            type=["docx", "pdf", "xlsx"]
        )

        save_button = st.form_submit_button(
            "Save Template",
            disabled=not database_available
        )

    if save_button:

        if uploaded_file is None:
            st.error("Please select a file.")

        elif uploaded_file.size > MAX_FILE_SIZE:
            st.error("Maximum test file size is 6 MB.")

        elif uploaded_file.size == 0:
            st.error("The selected file is empty.")

        else:

            extension = Path(
                uploaded_file.name
            ).suffix.lower()

            if extension not in MIME_TYPES:
                st.error("Unsupported file format.")

            else:

                file_path = (
                    f"templates/{uuid4().hex}{extension}"
                )

                storage_saved = False

                try:

                    # SAVE FILE TO PRIVATE STORAGE

                    supabase.storage.from_(
                        BUCKET_NAME
                    ).upload(
                        path=file_path,
                        file=uploaded_file.getvalue(),
                        file_options={
                            "content-type": MIME_TYPES[extension],
                            "upsert": "false"
                        }
                    )

                    storage_saved = True

                    # SAVE METADATA TO DATABASE

                    supabase.table(TABLE_NAME).insert({
                        "template_name": uploaded_file.name,
                        "report_type": "Local File",
                        "country": "Italy",
                        "version": "1.0",
                        "status": "Test",
                        "file_path": file_path,
                        "description": "Technical test template"
                    }).execute()

                    st.session_state.upload_success = True
                    st.rerun()

                except Exception:

                    if storage_saved:
                        st.error(
                            "File uploaded, but database registration "
                            "could not be confirmed. Do not retry yet."
                        )
                        st.code(file_path)

                    else:
                        st.error(
                            "Upload could not be confirmed. "
                            "Check Storage permissions before retrying."
                        )
                        st.code(file_path)

    st.divider()

    # SAVED TEMPLATES

    st.subheader("Saved Templates")

    if database_available:

        if not templates:
            st.info("No templates available.")

        else:

            st.dataframe(
                [
                    {
                        "Template": item["template_name"],
                        "Report Type": item["report_type"],
                        "Country": item["country"],
                        "Version": item["version"],
                        "Status": item["status"]
                    }
                    for item in templates
                ],
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Download Template")

            template_options = {
                item["id"]: item
                for item in templates
            }

            selected_id = st.selectbox(
                "Select a saved template",
                options=list(template_options.keys()),
                format_func=lambda item_id: (
                    f"{template_options[item_id]['template_name']}"
                    f" (ID {item_id})"
                ),
                index=None
            )

            if selected_id is not None:

                selected_template = template_options[selected_id]

                try:
                    file_data = supabase.storage.from_(
                        BUCKET_NAME
                    ).download(
                        selected_template["file_path"]
                    )

                    extension = Path(
                        selected_template["file_path"]
                    ).suffix.lower()

                    st.download_button(
                        label="Download File",
                        data=file_data,
                        file_name=selected_template["template_name"],
                        mime=MIME_TYPES.get(
                            extension,
                            "application/octet-stream"
                        )
                    )

                except Exception:
                    st.error("Unable to download the selected file.")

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
