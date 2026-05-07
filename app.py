import streamlit as st
import requests
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
sys.path.insert(0, str(Path(__file__).parent))
from src.services.email_service import EmailService

API_URL = "http://localhost:8000/api"

st.set_page_config(page_title="AI Resume Ranker", layout="wide", page_icon="🎯", initial_sidebar_state="auto")

# Initialize session state
if 'results' not in st.session_state:
    st.session_state.results = None
if 'email_sent' not in st.session_state:
    st.session_state.email_sent = {}
if 'email_service' not in st.session_state:
    st.session_state.email_service = EmailService()

# Light Theme CSS
st.markdown("""
<style>
    .main {background: #f5f7fa;}
    .stMetric {background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); border: 1px solid #e1e8ed;}
    .stMetric label {color: #5a6c7d !important; font-weight: 600; font-size: 11px;}
    .stMetric [data-testid="stMetricValue"] {color: #2c3e50 !important; font-size: 13px;}
    h1, h2, h3 {color: #2c3e50 !important; font-weight: 700;}
    .candidate-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        margin: 10px 0;
        border-left: 4px solid #3498db;
        border: 1px solid #e1e8ed;
    }
    .rank-badge {
        background: #3498db;
        color: white;
        padding: 6px 16px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 16px;
    }
    .category-badge {
        background: #ecf0f1;
        color: #34495e;
        padding: 4px 12px;
        border-radius: 15px;
        font-size: 13px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("# 🎯 AI Resume Screening Dashboard")
st.divider()

# Input Section
col1, col2 = st.columns([3, 2])

with col1:
    st.markdown("#### 📝 Job Description")
    job_description = st.text_area("", height=200, placeholder="Enter job description...", label_visibility="collapsed")

with col2:
    st.markdown("#### 📤 Upload Resumes")
    top_n = st.slider("Top Candidates to Show", 1, 20, 5)
    upload_method = st.radio("", ["Individual Files", "Folder Path"], horizontal=True, label_visibility="collapsed")
    
    uploaded_files = []
    if "Individual" in upload_method:
        uploaded_files = st.file_uploader("", type=['pdf'], accept_multiple_files=True, label_visibility="collapsed")
    else:
        folder_path = st.text_input("", placeholder="Enter folder path", label_visibility="collapsed")
        if folder_path and Path(folder_path).exists():
            uploaded_files = list(Path(folder_path).glob("*.pdf"))
            st.success(f"✓ {len(uploaded_files)} PDFs found")

if st.button("🚀 Run AI Screening", type="primary", use_container_width=True):
    if not job_description.strip() or not uploaded_files:
        st.error("⚠️ Please provide job description and upload resumes")
    else:
        with st.spinner("🤖 Analyzing resumes with AI..."):
            try:
                files = [("resumes", (f.name, f.read() if hasattr(f, 'read') else open(f, "rb").read(), "application/pdf")) for f in uploaded_files]
                response = requests.post(f"{API_URL}/screen", data={"job_description": job_description, "top_n": top_n}, files=files)
                
                if response.status_code == 200:
                    st.session_state.results = response.json()
                    st.rerun()
                else:
                    st.error(f"❌ {response.json().get('detail', 'Error')}")
            except Exception as e:
                st.error(f"❌ {str(e)}")

# Results Dashboard
if st.session_state.results:
    results = st.session_state.results
    df = pd.DataFrame(results['results'])
    
    st.divider()
    st.success(f"✅ Successfully analyzed {results['total_processed']} resumes")
    
    # Metrics
    st.markdown("## 📊 Analytics Overview")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Resumes", results['total_processed'])
    with col2:
        st.metric("Top Candidates", len(df))
    with col3:
        st.metric("Average Score", f"{df['Hybrid_Score'].mean():.3f}")
    with col4:
        st.metric("Categories", df['Category'].nunique())
    
    st.divider()
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📈 Candidate Scores")
        fig = px.bar(df, x='Rank', y='Hybrid_Score', 
                     color_discrete_sequence=['#3498db'],
                     text='Hybrid_Score')
        fig.update_traces(texttemplate='%{text:.3f}', textposition='outside')
        fig.update_layout(
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(color='#2c3e50', size=12),
            xaxis=dict(title='Rank', gridcolor='#ecf0f1'),
            yaxis=dict(title='Score', gridcolor='#ecf0f1'),
            showlegend=False,
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 🎯 Category Distribution")
        category_counts = df['Category'].value_counts()
        fig = px.pie(values=category_counts.values, names=category_counts.index, 
                     hole=0.4, color_discrete_sequence=['#3498db', '#5dade2', '#85c1e9', '#aed6f1', '#d6eaf8'])
        fig.update_traces(textfont=dict(color='white', size=14))
        fig.update_layout(
            paper_bgcolor='white',
            font=dict(color='#2c3e50', size=12),
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Candidates List
    st.markdown("## 🏆 Ranked Candidates")
    
    for idx, row in df.iterrows():
        st.markdown(f"""
        <div class="candidate-card">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                <div>
                    <span class="rank-badge">#{row['Rank']}</span>
                    <span style="font-size: 20px; font-weight: 700; margin-left: 12px; color: #2c3e50;">{row.get('Name', row['File'].replace('.pdf', ''))}</span>
                </div>
                <span class="category-badge">{row['Category']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📧 Email", row['Email'])
        with col2:
            st.metric("📱 Phone", row['Phone'])
        with col3:
            st.metric("🎯 Score", f"{row['Hybrid_Score']:.4f}")
        with col4:
            st.metric("📊 SBERT", f"{row['SBERT_Score']:.4f}")
        
        with st.expander("📋 View Details"):
            tab1, tab2 = st.tabs(["AI Feedback", "Send Email"])
            
            with tab1:
                st.info(row['Feedback'])
            
            with tab2:
                email_content = st.text_area("Email", row['Email_Content'], height=180, key=f"email_{idx}")
                
                col_a, col_b = st.columns([1, 4])
                with col_a:
                    if st.button("📤 Send", key=f"send_{idx}"):
                        success = st.session_state.email_service.send_email(row['Email'], f"{row['Category']} Position", email_content)
                        if success:
                            st.session_state.email_sent[idx] = True
                            st.rerun()
                with col_b:
                    if st.session_state.email_sent.get(idx):
                        st.success(f"✅ Sent to {row['Email']}")
    
    st.divider()
    
    # Export
    col1, col2 = st.columns(2)
    with col1:
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download Report (CSV)", csv, "results.csv", "text/csv", use_container_width=True)
    with col2:
        if st.button("🔄 New Screening", use_container_width=True):
            st.session_state.results = None
            st.session_state.email_sent = {}
            st.rerun()

st.divider()
