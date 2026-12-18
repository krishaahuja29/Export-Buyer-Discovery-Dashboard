# Export Buyer Discovery & Email Marketing Dashboard

A Streamlit prototype based on the assessment video. It organizes researched buyer leads, imports CSV files, checks email syntax, classifies leads with simple keyword rules, prevents duplicate company/email records, drafts outreach messages, and reports on leads.

## 1. Run locally

Install Python 3.10 or newer.

### Windows PowerShell

```powershell
cd Export-Buyer-Discovery-Dashboard
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser, usually at `http://localhost:8501`.

## 2. Try the demo

1. Open **Overview**.
2. Click **Load demo data**.
3. Explore **Lead Management**, **Reports**, and **Email Campaign**.
4. Use **Import Leads** to upload your own CSV.

CSV column names supported:
`name, company, email, phone, website, country, state, city, product, buyer_type, source, notes`

Missing columns are left blank. Duplicate records are skipped using the company + email combination.

## 3. Deploy with Streamlit Community Cloud

1. Create a GitHub repository, for example `Export-Buyer-Discovery-Dashboard`.
2. Upload `app.py`, `requirements.txt`, and `README.md`.
3. Sign in to Streamlit Community Cloud using GitHub.
4. Create a new app and select your repository, branch, and `app.py`.
5. Deploy. Share the generated public app URL with the recruiter.

Official deployment guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app

## 4. Important scope and limitations

This is a functional prototype, not a fully integrated production system.

- Email checking verifies **format only**; it does not verify mailbox existence or deliverability.
- Buyer classification uses simple keyword rules; Gemini AI is not connected.
- The app does not scrape Google, LinkedIn, Facebook, Google Maps, or business directories. Research leads manually or use authorized APIs and upload a CSV.
- The email module saves campaign drafts and recipient logs. It does **not** send emails.
- Do not upload sensitive personal data. Use business contact information responsibly and follow applicable privacy, platform, and anti-spam rules.
- The local SQLite database is suitable for a demo. For public deployment, use a managed database and add authentication/access controls before storing real leads.

## 5. Suggested assessment submission

In the Google Form answer, include:
- A short video summary.
- One sentence describing the dashboard modules.
- The deployed Streamlit URL (after deployment).
- The GitHub repository URL.

Do not claim that Gmail sending, Gemini AI, live web scraping, or real mailbox verification is implemented unless you build and test those integrations.
