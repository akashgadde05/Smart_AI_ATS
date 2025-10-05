import streamlit as st
from components.pages import show_resume_builder, show_resume_analyzer, show_bulk_analyzer, show_about_page

# Page configuration
st.set_page_config(
    page_title="Smart ATS Resume Builder & Analyzer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c5aa0;
        margin: 20px 0 10px 0;
        border-bottom: 2px solid #e0e0e0;
        padding-bottom: 5px;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    .success-card {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
    }
    .warning-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
    }
    .info-card {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
    }
    .step-indicator {
        background: #f8f9fa;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
        border-left: 5px solid #1f77b4;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    .analysis-score {
        font-size: 2rem;
        font-weight: bold;
        text-align: center;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .score-excellent { background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); color: white; }
    .score-good { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); color: white; }
    .score-average { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; }
    .score-poor { background: linear-gradient(135deg, #ff6b6b 0%, #ee5a52 100%); color: white; }
    
    .course-recommendation {
        background: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
        position: relative;
    }
    .platform-badge {
        display: inline-block;
        padding: 3px 8px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: bold;
        margin-right: 5px;
    }
    .coursera { background: #0056d3; color: white; }
    .udemy { background: #a435f0; color: white; }
    .edx { background: #02262b; color: white; }
    .linkedin { background: #0077b5; color: white; }
    .youtube { background: #ff0000; color: white; }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application interface"""
    
    # Header
    st.markdown('<div class="main-header">🤖 Smart ATS Resume Builder & Analyzer</div>', unsafe_allow_html=True)
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["Resume Builder", "Resume Analyzer", "Bulk Analysis", "About"]
    )
    
    if page == "Resume Builder":
        show_resume_builder()
    elif page == "Resume Analyzer":
        show_resume_analyzer()
    elif page == "Bulk Analysis":
        show_bulk_analyzer()
    else:
        show_about_page()

if __name__ == "__main__":
    main()