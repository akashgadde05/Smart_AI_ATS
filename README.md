# 🤖 Smart ATS Resume Builder & Analyzer

An AI-powered application designed to help job seekers create and optimize their resumes for Applicant Tracking Systems (ATS). This tool provides comprehensive resume analysis, personalized recommendations, and course suggestions to improve your job application success rate.

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)

## 🌟 Features

### 📝 Resume Builder
- **Interactive Form**: Step-by-step resume creation with guided prompts
- **ATS-Optimized Templates**: Professional layouts that pass through ATS filters
- **Real-time Validation**: Instant feedback on content quality
- **PDF Generation**: High-quality, professional PDF output

### 🔍 Resume Analyzer
- **AI-Powered Analysis**: Advanced algorithms analyze resume content
- **ATS Compatibility Check**: Identifies potential ATS issues
- **Skills Gap Analysis**: Compares your skills with industry standards
- **Quantitative Scoring**: Detailed scoring across multiple dimensions

### 📚 Course Recommendations
- **Personalized Learning**: Suggests courses based on missing skills
- **Multiple Platforms**: Recommendations from Coursera, Udemy, edX, and more
- **Skill Development**: Focus on in-demand technical skills

### 📦 Bulk Analysis
- **HR-Friendly**: Perfect for recruiters and HR teams
- **Batch Processing**: Analyze multiple resumes simultaneously
- **Comparative Analysis**: Rank and compare candidates

## 🏗️ Technical Architecture

- **Frontend**: Streamlit for interactive web interface
- **Text Processing**: PyPDF2 and python-docx for document parsing
- **PDF Generation**: ReportLab for professional PDF creation
- **Data Visualization**: Plotly for interactive charts
- **Natural Language Processing**: TextBlob for text analysis

## 📊 Analysis Metrics

1. **Content Length**: Optimal word count analysis
2. **Skills Assessment**: Technical and soft skills evaluation  
3. **Experience Analysis**: Professional experience indicators
4. **Quantification**: Presence of metrics and achievements
5. **ATS Compatibility**: Format and structure optimization
6. **Section Completeness**: Essential resume sections check
7. **Readability**: Text clarity and structure analysis

## 🎖️ Scoring System

- **85-100**: Excellent - ATS optimized
- **70-84**: Good - Minor improvements needed
- **55-69**: Average - Several areas need attention  
- **Below 55**: Needs improvement - Major optimization required

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/smart-ats-resume-analyzer.git
cd smart-ats-resume-analyzer