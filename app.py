import streamlit as st
import pandas as pd
import sqlite3
import re
from datetime import datetime
from pathlib import Path

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "buyers.db"

st.set_page_config(page_title="Export Buyer Discovery", page_icon="🌍", layout="wide")

# ---------- Database ----------
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS buyers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                company TEXT,
                email TEXT,
                phone TEXT,
                website TEXT,
                country TEXT,
                state TEXT,
                city TEXT,
                product TEXT,
                buyer_type TEXT,
                source TEXT,
                email_status TEXT,
                notes TEXT,
                created_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS campaign_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT,
                subject TEXT,
                status TEXT,
                created_at TEXT
            )
        """)

def email_status(value):
    if not isinstance(value, str) or not value.strip():
        return "Missing"
    return "Valid format" if re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", value.strip()) else "Invalid format"

def classify_buyer(company, notes=""):
    text = f"{company or ''} {notes or ''}".lower()
    business_terms = ["llc", "inc", "ltd", "limited", "store", "shop", "retail", "wholesale",
                      "import", "distributor", " showroom", "company", "trading", "wellness"]
    return "Business buyer" if any(term in text for term in business_terms) else "Needs review"

def load_buyers():
    with get_conn() as conn:
        return pd.read_sql_query("SELECT * FROM buyers ORDER BY id DESC", conn)

def insert_records(df):
    required = ["name", "company", "email", "phone", "website", "country", "state", "city",
                "product", "buyer_type", "source", "email_status", "notes"]
    for col in required:
        if col not in df.columns:
            df[col] = ""
    df = df[required].fillna("")
    rows = []
    for _, r in df.iterrows():
        rows.append((
            str(r["name"]).strip(), str(r["company"]).strip(), str(r["email"]).strip(),
            str(r["phone"]).strip(), str(r["website"]).strip(), str(r["country"]).strip(),
            str(r["state"]).strip(), str(r["city"]).strip(), str(r["product"]).strip(),
            str(r["buyer_type"]).strip() or classify_buyer(r["company"], r["notes"]),
            str(r["source"]).strip(), email_status(str(r["email"])),
            str(r["notes"]).strip(), datetime.now().isoformat(timespec="seconds")
        ))
    added, skipped = 0, 0
    with get_conn() as conn:
        for row in rows:
            email = row[2].lower()
            company = row[1].lower()
            exists = conn.execute(
                "SELECT 1 FROM buyers WHERE lower(email)=? AND lower(company)=? LIMIT 1",
                (email, company)
            ).fetchone()
            if exists:
                skipped += 1
                continue
            conn.execute("""INSERT INTO buyers
                (name,company,email,phone,website,country,state,city,product,buyer_type,
                 source,email_status,notes,created_at)
                 VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", row)
            added += 1
    return added, skipped

init_db()

# ---------- Sidebar ----------
st.sidebar.title("🌍 Export Outreach")
st.sidebar.caption("Buyer discovery • Lead quality • Outreach")
page = st.sidebar.radio("Navigate", [
    "Overview", "Lead Management", "Import Leads", "Email Campaign", "Reports", "About"
])
st.sidebar.divider()
st.sidebar.caption("Demo product: Singing bowls")
st.sidebar.caption("Target market example: United States")

# ---------- Helpers ----------
def metric_cards(df):
    total = len(df)
    valid = int((df["email_status"] == "Valid format").sum()) if total else 0
    invalid = int((df["email_status"] == "Invalid format").sum()) if total else 0
    missing = int((df["email_status"] == "Missing").sum()) if total else 0
    business = int((df["buyer_type"] == "Business buyer").sum()) if total else 0
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total leads", total)
    c2.metric("Valid email formats", valid)
    c3.metric("Invalid / missing", invalid + missing)
    c4.metric("Business buyers", business)

def add_demo_data():
    sample = pd.DataFrame([
        {"name":"Jordan Lee","company":"Harmony Wellness Store","email":"jordan@example.com",
         "phone":"+1 555 010 1001","website":"https://example.com","country":"United States",
         "state":"Texas","city":"Houston","product":"Singing bowls","source":"Demo data",
         "notes":"Wellness and meditation products"},
        {"name":"Taylor Morgan","company":"Global Home Decor LLC","email":"taylor@example.org",
         "phone":"+1 555 010 1002","website":"https://example.org","country":"United States",
         "state":"California","city":"Los Angeles","product":"Singing bowls","source":"Demo data",
         "notes":"Home decor retailer"},
        {"name":"Alex Kim","company":"Independent buyer","email":"not-an-email",
         "phone":"","website":"","country":"United States","state":"New York","city":"New York",
         "product":"Singing bowls","source":"Demo data","notes":"Needs contact verification"}
    ])
    return insert_records(sample)

# ---------- Pages ----------
st.title("Export Buyer Discovery & Email Marketing Dashboard")
st.caption("A prototype to organize potential international buyers and prepare targeted outreach.")

if page == "Overview":
    df = load_buyers()
    st.subheader("Business overview")
    metric_cards(df)
    left, right = st.columns(2)
    with left:
        st.markdown("#### Leads by country")
        if len(df):
            st.bar_chart(df["country"].replace("", "Not specified").value_counts())
        else:
            st.info("No leads yet. Import a CSV or add demo records.")
    with right:
        st.markdown("#### Leads by buyer classification")
        if len(df):
            st.bar_chart(df["buyer_type"].replace("", "Needs review").value_counts())
        else:
            st.info("Classification results will appear here.")
    st.markdown("#### Recent leads")
    if len(df):
        st.dataframe(df[["name","company","email","country","city","buyer_type","email_status"]].head(8),
                     width="stretch", hide_index=True)
    col1, col2 = st.columns([1,3])
    with col1:
        if st.button("Load demo data", type="primary"):
            added, skipped = add_demo_data()
            st.success(f"Added {added} demo leads; skipped {skipped} duplicates.")
            st.rerun()
    with col2:
        st.caption("Demo contacts are fictional examples. Replace them with researched, permission-appropriate business leads.")

elif page == "Lead Management":
    st.subheader("Lead management")
    df = load_buyers()
    if df.empty:
        st.info("No leads available. Add a lead or import a CSV first.")
    else:
        f1, f2, f3 = st.columns(3)
        countries = ["All"] + sorted([x for x in df["country"].dropna().unique() if x])
        types = ["All"] + sorted([x for x in df["buyer_type"].dropna().unique() if x])
        statuses = ["All"] + sorted([x for x in df["email_status"].dropna().unique() if x])
        country_filter = f1.selectbox("Country", countries)
        type_filter = f2.selectbox("Buyer type", types)
        status_filter = f3.selectbox("Email status", statuses)
        search = st.text_input("Search name, company, email or product")
        view = df.copy()
        if country_filter != "All": view = view[view["country"] == country_filter]
        if type_filter != "All": view = view[view["buyer_type"] == type_filter]
        if status_filter != "All": view = view[view["email_status"] == status_filter]
        if search:
            mask = view.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
            view = view[mask]
        st.dataframe(view.drop(columns=["created_at"], errors="ignore"), width="stretch", hide_index=True)
        st.download_button("Download filtered leads (CSV)", view.to_csv(index=False).encode("utf-8"),
                           "filtered_buyer_leads.csv", "text/csv")
        ids = df["id"].tolist()
        selected_id = st.selectbox("Select lead ID to delete", ids)
        if st.button("Delete selected lead"):
            with get_conn() as conn:
                conn.execute("DELETE FROM buyers WHERE id=?", (int(selected_id),))
            st.success("Lead deleted.")
            st.rerun()

    st.markdown("#### Add a lead manually")
    with st.form("add_lead"):
        c1,c2,c3 = st.columns(3)
        name = c1.text_input("Contact name")
        company = c2.text_input("Company / store")
        email = c3.text_input("Email")
        phone = c1.text_input("Phone")
        website = c2.text_input("Website")
        country = c3.text_input("Country")
        state = c1.text_input("State")
        city = c2.text_input("City")
        product = c3.text_input("Product", value="Singing bowls")
        source = c1.selectbox("Lead source", ["Google Search","Google Maps","LinkedIn","Business directory","Referral","Other"])
        notes = c2.text_input("Notes")
        submitted = st.form_submit_button("Save lead", type="primary")
        if submitted:
            record = pd.DataFrame([{"name":name,"company":company,"email":email,"phone":phone,
                "website":website,"country":country,"state":state,"city":city,"product":product,
                "source":source,"notes":notes}])
            added, skipped = insert_records(record)
            if added:
                st.success("Lead saved.")
                st.rerun()
            else:
                st.warning("This company/email combination already exists. Duplicate was skipped.")

elif page == "Import Leads":
    st.subheader("Import buyer leads")
    st.write("Upload a CSV file. Column names are matched case-insensitively; unsupported or missing fields are left blank.")
    st.code("name,company,email,phone,website,country,state,city,product,source,notes", language="text")
    uploaded = st.file_uploader("Choose CSV file", type=["csv"])
    if uploaded:
        try:
            incoming = pd.read_csv(uploaded)
            incoming.columns = [str(c).strip().lower().replace(" ", "_") for c in incoming.columns]
            st.write("Preview")
            st.dataframe(incoming.head(10), width="stretch")
            if st.button("Import leads", type="primary"):
                added, skipped = insert_records(incoming)
                st.success(f"Import complete: {added} added, {skipped} duplicate records skipped.")
        except Exception as e:
            st.error(f"Could not read CSV: {e}")
    st.info("Tip: Use publicly available business contact details responsibly and follow applicable privacy, platform and anti-spam rules.")

elif page == "Email Campaign":
    st.subheader("Email campaign builder")
    df = load_buyers()
    eligible = df[(df["email_status"] == "Valid format") & (df["email"].str.strip() != "")] if len(df) else df
    st.metric("Leads with valid email format", len(eligible))
    if len(eligible):
        st.dataframe(eligible[["name","company","email","country","buyer_type"]], width="stretch", hide_index=True)
    st.markdown("#### Compose outreach email")
    with st.form("campaign"):
        subject = st.text_input("Subject", "Product introduction – Singing bowls from India")
        message = st.text_area("Message", """Hello,

I am reaching out to introduce our range of singing bowls from India. We would be happy to share product details, specifications and pricing for your consideration.

Please let us know if this category is relevant to your business.

Best regards,
[Your name]
[Company name]
[Contact details]""", height=220)
        attach = st.text_input("Product presentation PDF path (optional)", "product_catalogue.pdf")
        selected = st.multiselect("Choose recipients", eligible["email"].tolist() if len(eligible) else [])
        save = st.form_submit_button("Save campaign draft")
    if save:
        if not selected:
            st.warning("Select at least one recipient with a valid email format.")
        else:
            with get_conn() as conn:
                for address in selected:
                    conn.execute("INSERT INTO campaign_log(email,subject,status,created_at) VALUES (?,?,?,?)",
                                 (address, subject, "Draft saved — not sent", datetime.now().isoformat(timespec="seconds")))
            st.success(f"Saved draft for {len(selected)} recipient(s). No emails were sent.")
            export_df = pd.DataFrame([{"recipient":a,"subject":subject,"message":message,"attachment":attach} for a in selected])
            st.download_button("Download email draft", export_df.to_csv(index=False).encode("utf-8"),
                               "email_campaign_draft.csv", "text/csv")
    st.warning("This prototype prepares and logs campaign drafts only. It does not send emails. Connect an authorized email provider and add consent, unsubscribe and rate-limit safeguards before sending real campaigns.")

elif page == "Reports":
    st.subheader("Reports")
    df = load_buyers()
    with get_conn() as conn:
        logs = pd.read_sql_query("SELECT * FROM campaign_log ORDER BY id DESC", conn)
    metric_cards(df)
    if len(df):
        report = df.groupby(["country","buyer_type"], dropna=False).size().reset_index(name="lead_count")
        st.markdown("#### Leads by country and buyer type")
        st.dataframe(report, width="stretch", hide_index=True)
        st.download_button("Download all leads", df.to_csv(index=False).encode("utf-8"),
                           "all_buyer_leads.csv", "text/csv")
    st.markdown("#### Campaign draft history")
    if len(logs):
        st.dataframe(logs, width="stretch", hide_index=True)
    else:
        st.info("No campaign drafts saved yet.")

else:
    st.subheader("About this prototype")
    st.write("""
    This prototype demonstrates the workflow described in the assessment video:
    buyer discovery, contact-data organization, email-format checking, lead classification,
    duplicate prevention, campaign drafting, and reporting.

    **Important limitations**
    - Email validation checks syntax only. It does not prove that a mailbox exists or can receive mail.
    - Buyer classification is a simple keyword-based starting point, not a Gemini AI integration.
    - The app does not scrape Google, LinkedIn, Facebook or directories.
    - The app does not send email. It saves drafts and recipient logs.
    - Real deployment should use secure authentication, access controls, encrypted secrets,
      consent-based outreach, unsubscribe handling, and relevant privacy/anti-spam compliance.
    """)
    st.markdown("**Suggested next integrations:** authorized business-data APIs, Gemini API for lead classification, and Gmail API for opt-in outreach.")
