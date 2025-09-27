# seed_jobs.py
# Usage: python seed_jobs.py
# This script inserts many corporate job records into your SQLite DB.
# Adjust DB_PATH if your DB file is named differently (joblink_lite.db or joblink.db).

import sqlite3
import os

# change filename if your DB is joblink.db
DB_PATH = 'joblink_lite.db' if os.path.exists('joblink_lite.db') else 'joblink.db'

jobs = [
    ("Software Engineer", "TechWorks", "Bengaluru, IN", "FT", 2, "Develop and maintain full-stack web applications using modern frameworks."),
    ("Senior Software Engineer", "TechWorks", "Bengaluru, IN", "FT", 5, "Lead backend systems design, mentoring, code reviews and performance tuning."),
    ("Frontend Developer", "PixelForge", "Remote", "FT", 2, "Build responsive user interfaces with React and modern CSS."),
    ("Backend Developer", "DataCore", "Hyderabad, IN", "FT", 3, "Design scalable APIs and database schemas, optimize queries."),
    ("Mobile App Engineer (Android)", "MobileLab", "Pune, IN", "FT", 2, "Develop Android apps using Kotlin and Jetpack libraries."),
    ("iOS Developer", "MobileLab", "Mumbai, IN", "FT", 3, "Build native iOS apps using Swift and modern design patterns."),
    ("Data Scientist", "DataLab", "Mumbai, IN", "FT", 3, "Build and deploy ML models, perform data analysis and feature engineering."),
    ("Machine Learning Engineer", "AIWorks", "Bengaluru, IN", "FT", 4, "Productionize ML models, work with MLOps and model monitoring."),
    ("DevOps Engineer", "CloudCorp", "Bengaluru, IN", "FT", 2, "Manage CI/CD, container orchestration and infra-as-code."),
    ("Cloud Architect", "CloudCorp", "Remote", "FT", 6, "Design cloud solutions and migration strategies on AWS/GCP/Azure."),
    ("QA Engineer", "AssureSoft", "Chennai, IN", "FT", 2, "Write automated tests, own QA pipelines and reliability testing."),
    ("Product Manager", "InnovateX", "Delhi, IN", "FT", 4, "Drive product vision, roadmap, and coordinate engineering efforts."),
    ("Project Manager", "InfraBuild", "Bengaluru, IN", "FT", 4, "Manage cross-functional delivery, stakeholders and timelines."),
    ("Business Analyst", "BizSolve", "Mumbai, IN", "FT", 2, "Analyze business requirements and translate to functional specs."),
    ("UX / UI Designer", "PixelForge", "Remote", "FT", 2, "Design user-centric interfaces and conduct usability testing."),
    ("Graphic Designer", "CreativeHouse", "Pune, IN", "FT", 2, "Create visuals, marketing creatives and brand assets."),
    ("Marketing Manager", "BrandUp", "Mumbai, IN", "FT", 3, "Plan campaigns, growth marketing and performance analysis."),
    ("Social Media Manager", "BrandUp", "Remote", "FT", 2, "Create content and grow presence across socials."),
    ("Sales Executive", "SalesPro", "Delhi, IN", "FT", 1, "Find leads, close deals, and manage client relationships."),
    ("Account Manager", "SalesPro", "Bengaluru, IN", "FT", 3, "Own post-sales relationships, upsells and renewals."),
    ("Customer Success Manager", "HappyClient", "Remote", "FT", 2, "Drive adoption and retention for enterprise customers."),
    ("HR / Talent Acquisition Specialist", "PeopleFirst", "Mumbai, IN", "FT", 2, "Manage hiring, interviews and candidate experience."),
    ("Recruitment Specialist", "PeopleFirst", "Remote", "FT", 1, "Source candidates and coordinate hiring process."),
    ("Finance Analyst", "FinSight", "Mumbai, IN", "FT", 2, "Financial planning, analysis, forecasting and reporting."),
    ("Risk Analyst", "RiskGuard", "Bengaluru, IN", "FT", 3, "Analyze financial and operational risks and controls."),
    ("Compliance Officer", "TrustBank", "Mumbai, IN", "FT", 4, "Ensure regulatory compliance and internal policies."),
    ("Legal Counsel", "LawDesk", "Delhi, IN", "FT", 5, "Provide corporate legal advice and contract review."),
    ("Operations Manager", "OpsOne", "Bengaluru, IN", "FT", 4, "Ensure smooth business operations and process improvements."),
    ("Supply Chain Manager", "LogiChain", "Pune, IN", "FT", 3, "Manage procurement, suppliers and logistics."),
    ("Technical Writer", "DocuTech", "Remote", "FT", 2, "Write docs, API guides and developer onboarding materials.")
]

def ensure_table(conn):
    cur = conn.cursor()
    # Ensure jobs table exists (DDL compat)
    cur.execute('''
    CREATE TABLE IF NOT EXISTS jobs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      company TEXT,
      location TEXT,
      type TEXT,
      experience INTEGER,
      description TEXT,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    ''')
    conn.commit()

def seed():
    if not os.path.exists(DB_PATH):
        print(f"Database {DB_PATH} not found. Make sure you're in the project folder and DB exists.")
        return
    conn = sqlite3.connect(DB_PATH)
    ensure_table(conn)
    cur = conn.cursor()
    inserted = 0
    for j in jobs:
        cur.execute('INSERT INTO jobs (title,company,location,type,experience,description) VALUES (?,?,?,?,?,?)', j)
        inserted += 1
    conn.commit()
    conn.close()
    print(f"Inserted {inserted} jobs into {DB_PATH}.")

if __name__ == '__main__':
    seed()
