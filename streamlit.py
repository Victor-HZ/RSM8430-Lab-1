# app.py
import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

st.set_page_config(page_title="Interactive Resume", page_icon="📄", layout="wide")

# -------------------------
# 0) EDIT THESE FIELDS (personalization)
# -------------------------
PROFILE = {
    "name": "YOUR NAME HERE",
    "headline": "MMA @ Rotman | Finance + Data Analytics | Seeking Summer Internship",
    "location": "Toronto, ON",
    "email": "your.email@example.com",
    "linkedin": "https://linkedin.com/in/your-handle",
    "github": "https://github.com/your-handle",
    "summary": (
        "Replace this with a 3–4 sentence summary. Focus on measurable outcomes, your niche, "
        "and what roles you want. No fluff."
    ),
}

EDUCATION = [
    {
        "Program": "Master of Management Analytics (MMA)",
        "School": "Rotman School of Management, University of Toronto",
        "Dates": "Aug 2025 – Jul 2026",
        "Highlights": "GPA: X.XX | Relevant: ML, Databases, Optimization",
    },
    {
        "Program": "BCom (Specialist in Management, Minor in CS & Econ)",
        "School": "University of Toronto (Rotman Commerce)",
        "Dates": "Sep 2021 – Jun 2025",
        "Highlights": "CGPA: X.XX | Dean’s List: 2022–2024",
    },
]

EXPERIENCE = [
    {
        "Role": "Investment Intern",
        "Company": "Company Name",
        "Location": "Toronto, ON",
        "Start": "2025-05-01",
        "End": "2025-08-31",
        "ImpactLevel": 4,  # 1–5
        "Bullets": [
            "Built an ETL pipeline to pull market data and generate weekly performance reports (cut manual time by XX%).",
            "Performed stress tests on strategies across FX/crypto scenarios; delivered risk memo to PM.",
            "Developed client suitability summaries using risk profiles and product characteristics.",
        ],
        "Tags": ["Finance", "Data", "ETL", "Risk"],
    },
    {
        "Role": "Mortgage Investment Trust Analyst Intern",
        "Company": "Company Name",
        "Location": "Toronto, ON",
        "Start": "2024-05-01",
        "End": "2024-08-31",
        "ImpactLevel": 5,
        "Bullets": [
            "Assessed borrower risk using LTV/DSCR/ICR; recommended approval/decline with justification.",
            "Ran AML/credit checks and ensured FINTRAC-aligned documentation completeness.",
            "Replaced subscribed software with a shared spreadsheet workflow saving ~$X,XXX/month.",
        ],
        "Tags": ["Credit", "AML", "Ops", "Excel"],
    },
    {
        "Role": "Equity Research Analyst Intern",
        "Company": "Company Name",
        "Location": "Beijing, CN",
        "Start": "2023-05-01",
        "End": "2023-08-31",
        "ImpactLevel": 4,
        "Bullets": [
            "Generated research ideas using competitor/market data; pitched to supervisor for coverage.",
            "Built valuation drivers and comparable analysis; supported report drafts with data tables.",
            "Used Bloomberg/Wind/CapitalIQ and public filings to triangulate key operating metrics.",
        ],
        "Tags": ["Research", "Valuation", "Markets"],
    },
]

PROJECTS = [
    {
        "Name": "Fraud Detection (Logistic Regression)",
        "Type": "Data/ML",
        "Stack": "Python, Compustat",
        "Outcome": "Identified significant predictors; documented limitations and next steps.",
        "Link": "",
    },
    {
        "Name": "Valuation Project (DCF/WACC + Dashboard)",
        "Type": "Finance",
        "Stack": "Excel, Python, Power BI",
        "Outcome": "Delivered valuation + interactive dashboard for executive-style presentation.",
        "Link": "",
    },
    {
        "Name": "Trading System Prototype (Paper Trading)",
        "Type": "Quant",
        "Stack": "TradingView",
        "Outcome": "Backtested rule-based ideas and tracked performance under risk limits.",
        "Link": "",
    },
]

SKILLS = pd.DataFrame(
    [
        ["Python", "Technical", 85],
        ["SQL", "Technical", 75],
        ["Excel / Modeling", "Finance", 90],
        ["Valuation (DCF/Comps)", "Finance", 80],
        ["Risk Management", "Finance", 75],
        ["Power BI", "Analytics", 70],
        ["Bloomberg", "Finance", 65],
        ["Communication", "Professional", 75],
    ],
    columns=["Skill", "Category", "Proficiency"],
)

# -------------------------
# Sidebar controls (widgets)
# -------------------------
st.sidebar.title("Resume Controls")

view_mode = st.sidebar.selectbox(
    "View mode",
    ["Recruiter (Concise)", "Hiring Manager (Detailed)", "Technical (Data/ML Focus)"],
)

min_impact = st.sidebar.slider("Minimum impact level (1–5)", 1, 5, 3)

category_filter = st.sidebar.multiselect(
    "Skill categories",
    options=sorted(SKILLS["Category"].unique().tolist()),
    default=sorted(SKILLS["Category"].unique().tolist()),
)

show_projects = st.sidebar.checkbox("Show projects section", value=True)
show_links = st.sidebar.checkbox("Show links", value=True)

# -------------------------
# Header
# -------------------------
col1, col2 = st.columns([3, 2], vertical_alignment="center")

with col1:
    st.title(PROFILE["name"])
    st.subheader(PROFILE["headline"])
    st.write(f"{PROFILE['location']}  •  {PROFILE['email']}")

    if show_links:
        st.markdown(
            f"- LinkedIn: {PROFILE['linkedin']}\n"
            f"- GitHub: {PROFILE['github']}"
        )

with col2:
    st.info(PROFILE["summary"])

st.divider()

# -------------------------
# Education table (requirement: at least one table)
# -------------------------
st.header("Education")
edu_df = pd.DataFrame(EDUCATION)
st.dataframe(edu_df, use_container_width=True, hide_index=True)

st.divider()

# -------------------------
# Skills (table + chart)
# -------------------------
st.header("Skills")

skills_filtered = SKILLS[SKILLS["Category"].isin(category_filter)].copy()

c1, c2 = st.columns([2, 3])

with c1:
    st.caption("Skills table")
    st.dataframe(skills_filtered.sort_values("Proficiency", ascending=False), use_container_width=True, hide_index=True)

with c2:
    st.caption("Skills proficiency chart")
    chart = (
        alt.Chart(skills_filtered)
        .mark_bar()
        .encode(
            x=alt.X("Proficiency:Q", scale=alt.Scale(domain=[0, 100])),
            y=alt.Y("Skill:N", sort="-x"),
            tooltip=["Skill", "Category", "Proficiency"],
        )
        .properties(height=320)
    )
    st.altair_chart(chart, use_container_width=True)

st.divider()

# -------------------------
# Experience (filter + timeline chart)
# -------------------------
st.header("Experience")

exp_df = pd.DataFrame(EXPERIENCE)
exp_df["Start"] = pd.to_datetime(exp_df["Start"])
exp_df["End"] = pd.to_datetime(exp_df["End"])

# Filter by impact
exp_filtered = exp_df[exp_df["ImpactLevel"] >= min_impact].copy()
exp_filtered = exp_filtered.sort_values("Start", ascending=False)

# Display experience cards
for _, row in exp_filtered.iterrows():
    title = f"{row['Role']} — {row['Company']} ({row['Location']})"
    st.subheader(title)
    st.caption(f"{row['Start'].date()} → {row['End'].date()}  •  Impact level: {row['ImpactLevel']}/5")

    # Content length depends on view mode
    bullets = row["Bullets"]
    if view_mode == "Recruiter (Concise)":
        bullets = bullets[:2]
    elif view_mode == "Technical (Data/ML Focus)":
        bullets = [b for b in bullets if any(k in b.lower() for k in ["etl", "data", "model", "python", "sql", "pipeline", "backtest"])] or bullets[:2]

    for b in bullets:
        st.write(f"• {b}")

    st.write("Tags:", ", ".join(row["Tags"]))
    st.write("")

# Timeline chart (requirement: at least one chart)
st.subheader("Experience Timeline")

if len(exp_filtered) == 0:
    st.warning("No experience matches the current filters. Lower the minimum impact slider.")
else:
    timeline = (
        alt.Chart(exp_filtered)
        .mark_bar()
        .encode(
            y=alt.Y("Company:N", sort=alt.SortField(field="Start", order="descending")),
            x=alt.X("Start:T"),
            x2=alt.X2("End:T"),
            tooltip=["Role", "Company", "Location", "Start", "End", "ImpactLevel"],
        )
        .properties(height=250)
    )
    st.altair_chart(timeline, use_container_width=True)

st.divider()

# -------------------------
# Projects
# -------------------------
if show_projects:
    st.header("Projects")
    proj_df = pd.DataFrame(PROJECTS)

    proj_type = st.selectbox(
        "Filter projects by type",
        options=["All"] + sorted(proj_df["Type"].unique().tolist()),
    )

    if proj_type != "All":
        proj_df = proj_df[proj_df["Type"] == proj_type]

    for _, p in proj_df.iterrows():
        st.subheader(p["Name"])
        st.caption(f"{p['Type']} • Stack: {p['Stack']}")
        st.write(p["Outcome"])
        if p["Link"]:
            st.write("Link:", p["Link"])

st.divider()

# -------------------------
# Download as CSV (extra utility)
# -------------------------
st.header("Export")
st.download_button(
    label="Download skills as CSV",
    data=skills_filtered.to_csv(index=False).encode("utf-8"),
    file_name="skills.csv",
    mime="text/csv",
)

st.caption("Tip: Replace placeholders with your real resume content, keep metrics numeric, and remove anything unverifiable.")