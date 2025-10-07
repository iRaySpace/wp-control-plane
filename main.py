import asyncio
import streamlit as st
from service.account_service import AccountService
from service.deploy_service import DeployService
from session import load_session, clear_session, save_session


account_service = AccountService()
deploy_service = DeployService()


async def _login():
    st.markdown("""
    # :material/person: Login
    Please input your user credentials.
    """)
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        with st.spinner("Logging in..."):
            result = await account_service.auth(email, password)
            if result.get("status") == 401:
                st.error("❌ " + result.get("message"))
            else:
                save_session(result.get("token"))
                st.success("✅ Successfully logged in!")
                st.rerun()


async def _subdomain_creation():
    st.markdown("### :material/domain: Create Your Subdomain")
    
    left_col, right_col = st.columns([3, 1])
    with left_col:
        subdomain = st.text_input("Subdomain", placeholder="Subdomain", label_visibility="collapsed")
    with right_col:
        st.markdown(
            """
            <div style="margin-top: 0.35rem">.localtest.me</div>
            """,
            unsafe_allow_html=True,
        )

    if st.button("Deploy"):
        if not subdomain:
            st.error("❌ No subdomain set")
        else:
            with st.spinner("Starting up service..."):
                email = st.session_state.token
                result = await deploy_service.start_service(email, subdomain)
                st.write(result.get("message"))


async def _show_service(service):
    st.markdown(f"## Subdomains")

    st.markdown(f"### {service}")
    db_container, db_status = deploy_service.get_meta(service + "_db")
    color = "🟢" if db_status == "running" else "🟡" if db_status == "paused" else "🔴"
    st.markdown(f"**DB Status:** {color} `{db_status}`")

    wp_container, wp_status = deploy_service.get_meta(service + "_wordpress")
    color = "🟢" if wp_status == "running" else "🟡" if wp_status == "paused" else "🔴"
    st.markdown(f"**WordPress Status:** {color} `{wp_status}`")

    if st.button(f"View DB Logs"):
        logs = db_container.logs(tail=50).decode("utf-8")
        st.text_area(f"DB Logs", logs, height=300)

    if st.button(f"View WordPress Logs"):
        logs = wp_container.logs(tail=50).decode("utf-8")
        st.text_area(f"WordPress Logs", logs, height=300)


async def _dashboard():
    st.markdown("""
    # :material/space_dashboard: Dashboard
    """)
    
    if st.button("Logout"):
        clear_session()
        st.rerun()
    
    service = deploy_service.get_service(st.session_state.token)
    if not service:
        await _subdomain_creation()
    else:
        await _show_service(service)


def load_css():
    st.markdown("""
        <style>
        .card {
            padding: 1rem;
            border-radius: 1rem;
            background-color: var(--background-color);
            box-shadow: 0 2px 6px rgba(0,0,0,0.1);
            transition: 0.2s ease-in-out;
            border: 1px solid rgba(128,128,128,0.2);
        }
        .card:hover {
            transform: scale(1.02);
        }
        h3 {
            margin-bottom: 0.4rem;
        }
        .status {
            font-weight: 600;
        }
        :root {
            --background-color: #ffffff;
        }
        @media (prefers-color-scheme: dark) {
            :root {
                --background-color: #1e1e1e;
            }
        }
        .card-title {
            font-size: 16px;
            font-weight: 700;
            margin-bottom:6px;
        }
        </style>
    """, unsafe_allow_html=True)


async def main():
    st.set_page_config(
        page_title="WP Control Plane",
        layout="wide",
    )

    load_css()
    load_session()

    if not st.session_state.token:
        await _login()
    else:
        await _dashboard()


if __name__ == "__main__":
    asyncio.run(main())
