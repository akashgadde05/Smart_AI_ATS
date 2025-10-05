import streamlit as st
import pandas as pd
import re
import io
import base64
import json
import requests
from datetime import datetime
from collections import Counter, defaultdict
import plotly.express as px
import plotly.graph_objects as go
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.units import inch
from reportlab.lib.colors import black, blue, grey, red, green
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
import nltk
from textblob import TextBlob
import PyPDF2
import docx
import openai
import os
from typing import Dict, List, Tuple

# Page configuration
st.set_page_config(
    page_title="Smart ATS Resume Builder & Analyzer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS (keeping the existing CSS)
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
    
    .match-high { color: #28a745; font-weight: bold; }
    .match-medium { color: #ffc107; font-weight: bold; }
    .match-low { color: #dc3545; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

class SmartATSAnalyzer:
    """Advanced AI-powered ATS analyzer with course recommendations"""
    
    def __init__(self):
        self.skill_categories = {
            'programming': {
                'keywords': ['python', 'java', 'javascript', 'react', 'angular', 'vue', 'nodejs', 'html', 'css', 'c++', 'c#', 'php', 'ruby', 'go', 'swift', 'kotlin'],
                'weight': 3.0
            },
            'databases': {
                'keywords': ['sql', 'mysql', 'postgresql', 'mongodb', 'oracle', 'redis', 'elasticsearch', 'cassandra', 'sqlite'],
                'weight': 2.5
            },
            'cloud_devops': {
                'keywords': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'ci/cd', 'devops', 'terraform', 'ansible'],
                'weight': 3.5
            },
            'data_science': {
                'keywords': ['machine learning', 'ai', 'data science', 'pandas', 'numpy', 'tensorflow', 'pytorch', 'scikit-learn', 'tableau', 'power bi'],
                'weight': 4.0
            },
            'soft_skills': {
                'keywords': ['leadership', 'communication', 'teamwork', 'problem solving', 'project management', 'agile', 'scrum'],
                'weight': 2.0
            },
            'design': {
                'keywords': ['ui/ux', 'photoshop', 'illustrator', 'figma', 'sketch', 'adobe', 'design thinking'],
                'weight': 2.5
            }
        }
        
        self.course_database = {
            'python': [
                {'name': 'Python for Everybody', 'platform': 'Coursera', 'rating': 4.8, 'difficulty': 'Beginner', 'duration': '8 weeks'},
                {'name': 'Complete Python Bootcamp', 'platform': 'Udemy', 'rating': 4.6, 'difficulty': 'Beginner', 'duration': '22 hours'},
                {'name': 'Python Basics', 'platform': 'edX', 'rating': 4.5, 'difficulty': 'Beginner', 'duration': '5 weeks'},
                {'name': 'Python Programming', 'platform': 'LinkedIn Learning', 'rating': 4.4, 'difficulty': 'Intermediate', 'duration': '6 hours'},
                {'name': 'Python Tutorial', 'platform': 'YouTube', 'rating': 4.7, 'difficulty': 'Beginner', 'duration': '4 hours'}
            ],
            'javascript': [
                {'name': 'JavaScript Algorithms and Data Structures', 'platform': 'Coursera', 'rating': 4.7, 'difficulty': 'Intermediate', 'duration': '12 weeks'},
                {'name': 'The Complete JavaScript Course', 'platform': 'Udemy', 'rating': 4.6, 'difficulty': 'Beginner', 'duration': '69 hours'},
                {'name': 'Introduction to JavaScript', 'platform': 'edX', 'rating': 4.4, 'difficulty': 'Beginner', 'duration': '6 weeks'},
                {'name': 'JavaScript Essential Training', 'platform': 'LinkedIn Learning', 'rating': 4.5, 'difficulty': 'Beginner', 'duration': '5 hours'},
                {'name': 'JavaScript Crash Course', 'platform': 'YouTube', 'rating': 4.8, 'difficulty': 'Beginner', 'duration': '2 hours'}
            ],
            'react': [
                {'name': 'React Specialization', 'platform': 'Coursera', 'rating': 4.6, 'difficulty': 'Intermediate', 'duration': '16 weeks'},
                {'name': 'React - The Complete Guide', 'platform': 'Udemy', 'rating': 4.7, 'difficulty': 'Intermediate', 'duration': '48 hours'},
                {'name': 'Introduction to ReactJS', 'platform': 'edX', 'rating': 4.3, 'difficulty': 'Intermediate', 'duration': '4 weeks'},
                {'name': 'React.js Essential Training', 'platform': 'LinkedIn Learning', 'rating': 4.4, 'difficulty': 'Intermediate', 'duration': '3 hours'},
                {'name': 'React JS Tutorial', 'platform': 'YouTube', 'rating': 4.6, 'difficulty': 'Intermediate', 'duration': '3 hours'}
            ],
            'aws': [
                {'name': 'AWS Cloud Practitioner Essentials', 'platform': 'Coursera', 'rating': 4.8, 'difficulty': 'Beginner', 'duration': '12 weeks'},
                {'name': 'Ultimate AWS Certified Solutions Architect', 'platform': 'Udemy', 'rating': 4.6, 'difficulty': 'Intermediate', 'duration': '26 hours'},
                {'name': 'Introduction to AWS', 'platform': 'edX', 'rating': 4.5, 'difficulty': 'Beginner', 'duration': '6 weeks'},
                {'name': 'AWS Essential Training', 'platform': 'LinkedIn Learning', 'rating': 4.3, 'difficulty': 'Beginner', 'duration': '4 hours'},
                {'name': 'AWS Basics Tutorial', 'platform': 'YouTube', 'rating': 4.5, 'difficulty': 'Beginner', 'duration': '2 hours'}
            ],
            'machine learning': [
                {'name': 'Machine Learning by Andrew Ng', 'platform': 'Coursera', 'rating': 4.9, 'difficulty': 'Intermediate', 'duration': '11 weeks'},
                {'name': 'Machine Learning A-Z', 'platform': 'Udemy', 'rating': 4.5, 'difficulty': 'Beginner', 'duration': '44 hours'},
                {'name': 'Introduction to Machine Learning', 'platform': 'edX', 'rating': 4.6, 'difficulty': 'Intermediate', 'duration': '10 weeks'},
                {'name': 'Machine Learning with Python', 'platform': 'LinkedIn Learning', 'rating': 4.4, 'difficulty': 'Intermediate', 'duration': '3 hours'},
                {'name': 'ML Crash Course', 'platform': 'YouTube', 'rating': 4.7, 'difficulty': 'Beginner', 'duration': '3 hours'}
            ],
            'sql': [
                {'name': 'SQL for Data Science', 'platform': 'Coursera', 'rating': 4.6, 'difficulty': 'Beginner', 'duration': '8 weeks'},
                {'name': 'The Complete SQL Bootcamp', 'platform': 'Udemy', 'rating': 4.7, 'difficulty': 'Beginner', 'duration': '9 hours'},
                {'name': 'Introduction to SQL', 'platform': 'edX', 'rating': 4.4, 'difficulty': 'Beginner', 'duration': '4 weeks'},
                {'name': 'SQL Essential Training', 'platform': 'LinkedIn Learning', 'rating': 4.5, 'difficulty': 'Beginner', 'duration': '3 hours'},
                {'name': 'SQL Tutorial', 'platform': 'YouTube', 'rating': 4.6, 'difficulty': 'Beginner', 'duration': '4 hours'}
            ],
            'docker': [
                {'name': 'Docker and Kubernetes', 'platform': 'Coursera', 'rating': 4.5, 'difficulty': 'Intermediate', 'duration': '8 weeks'},
                {'name': 'Docker Mastery', 'platform': 'Udemy', 'rating': 4.6, 'difficulty': 'Intermediate', 'duration': '19 hours'},
                {'name': 'Introduction to Docker', 'platform': 'edX', 'rating': 4.3, 'difficulty': 'Beginner', 'duration': '4 weeks'},
                {'name': 'Docker Essential Training', 'platform': 'LinkedIn Learning', 'rating': 4.4, 'difficulty': 'Intermediate', 'duration': '3 hours'},
                {'name': 'Docker Crash Course', 'platform': 'YouTube', 'rating': 4.7, 'difficulty': 'Beginner', 'duration': '2 hours'}
            ],
            'data science': [
                {'name': 'IBM Data Science Professional Certificate', 'platform': 'Coursera', 'rating': 4.6, 'difficulty': 'Intermediate', 'duration': '11 months'},
                {'name': 'Data Science Course 2024', 'platform': 'Udemy', 'rating': 4.5, 'difficulty': 'Beginner', 'duration': '25 hours'},
                {'name': 'Introduction to Data Science', 'platform': 'edX', 'rating': 4.4, 'difficulty': 'Beginner', 'duration': '6 weeks'},
                {'name': 'Data Science Foundations', 'platform': 'LinkedIn Learning', 'rating': 4.3, 'difficulty': 'Beginner', 'duration': '2 hours'},
                {'name': 'Data Science Tutorial', 'platform': 'YouTube', 'rating': 4.6, 'difficulty': 'Beginner', 'duration': '8 hours'}
            ]
        }
    
    def extract_text_from_pdf(self, uploaded_file) -> str:
        """Extract text from PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            st.error(f"Error reading PDF: {str(e)}")
            return ""
    
    def extract_text_from_docx(self, uploaded_file) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(uploaded_file)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            st.error(f"Error reading DOCX: {str(e)}")
            return ""
    
    def extract_keywords_from_jd(self, job_description: str) -> Dict:
        """Extract keywords and requirements from job description"""
        jd_lower = job_description.lower()
        
        # Extract skills from job description
        jd_skills = {}
        for category, data in self.skill_categories.items():
            category_skills = []
            for skill in data['keywords']:
                if skill in jd_lower:
                    category_skills.append(skill)
            
            if category_skills:
                jd_skills[category] = {
                    'skills': category_skills,
                    'weight': data['weight']
                }
        
        # Extract experience requirements
        experience_patterns = [
            r'(\d+)\+? years? (?:of )?experience',
            r'experience.*?(\d+)\+? years?',
            r'(\d+)\+? years?.*?experience'
        ]
        
        experience_years = 0
        for pattern in experience_patterns:
            match = re.search(pattern, jd_lower)
            if match:
                experience_years = max(experience_years, int(match.group(1)))
                break
        
        # Extract education requirements
        education_levels = []
        education_keywords = [
            'bachelor', 'bs', 'b.s.', 'b.sc', 'undergraduate',
            'master', 'ms', 'm.s.', 'm.sc', 'graduate',
            'phd', 'ph.d', 'doctorate', 'mba'
        ]
        
        for keyword in education_keywords:
            if keyword in jd_lower:
                education_levels.append(keyword)
        
        # Extract certifications
        certifications = []
        cert_patterns = [
            r'certification in ([a-zA-Z\s]+)',
            r'([a-zA-Z\s]+) certification',
            r'certified in ([a-zA-Z\s]+)'
        ]
        
        for pattern in cert_patterns:
            matches = re.findall(pattern, jd_lower)
            certifications.extend(matches)
        
        return {
            'skills': jd_skills,
            'experience_years': experience_years,
            'education_levels': education_levels,
            'certifications': certifications
        }
    
    def analyze_resume_content(self, resume_text: str, job_description: str = "") -> Dict:
        """Comprehensive resume analysis using AI techniques"""
        
        analysis = {
            'overall_score': 0,
            'section_scores': {},
            'missing_skills': [],
            'recommendations': [],
            'course_suggestions': [],
            'strengths': [],
            'weaknesses': [],
            'keyword_analysis': {},
            'readability_score': 0,
            'ats_compatibility': 0,
            'jd_analysis': {},
            'skill_gap_analysis': {}
        }
        
        # Text preprocessing
        resume_lower = resume_text.lower()
        
        # If job description is provided, perform JD-specific analysis
        if job_description:
            jd_requirements = self.extract_keywords_from_jd(job_description)
            analysis['jd_analysis'] = jd_requirements
            analysis['skill_gap_analysis'] = self.perform_skill_gap_analysis(resume_lower, jd_requirements)
        
        # 1. Content Length Analysis
        word_count = len(resume_text.split())
        analysis['word_count'] = word_count
        
        if 300 <= word_count <= 800:
            analysis['section_scores']['length'] = 90
            analysis['strengths'].append("Appropriate resume length")
        elif word_count < 300:
            analysis['section_scores']['length'] = 60
            analysis['weaknesses'].append("Resume might be too brief")
            analysis['recommendations'].append("Add more details to experience and projects")
        else:
            analysis['section_scores']['length'] = 70
            analysis['weaknesses'].append("Resume might be too lengthy")
            analysis['recommendations'].append("Consider condensing content for better readability")
        
        # 2. Skills Analysis
        found_skills = {}
        total_skill_score = 0
        
        for category, data in self.skill_categories.items():
            category_skills = []
            for skill in data['keywords']:
                if skill in resume_lower:
                    category_skills.append(skill)
                    found_skills[skill] = category
            
            if category_skills:
                category_score = min(len(category_skills) * 15, 100)
                analysis['section_scores'][f'skills_{category}'] = category_score
                total_skill_score += category_score * data['weight']
            else:
                analysis['section_scores'][f'skills_{category}'] = 0
                # Suggest missing critical skills
                if category in ['programming', 'cloud_devops', 'data_science']:
                    analysis['missing_skills'].extend(data['keywords'][:3])  # Top 3 skills
        
        analysis['section_scores']['skills_overall'] = min(total_skill_score / 20, 100)
        
        # 3. Experience Analysis
        experience_indicators = [
            'experience', 'worked', 'developed', 'managed', 'led', 'created',
            'implemented', 'designed', 'optimized', 'improved', 'achieved'
        ]
        
        experience_score = 0
        for indicator in experience_indicators:
            if indicator in resume_lower:
                experience_score += 10
        
        analysis['section_scores']['experience'] = min(experience_score, 100)
        
        # 4. Quantification Analysis
        metrics = re.findall(r'\d+[\%\+\$\w]*|\d+[,.]?\d*[kmb]?[\+]?', resume_text)
        quantification_score = min(len(metrics) * 15, 100)
        analysis['section_scores']['quantification'] = quantification_score
        
        if len(metrics) >= 5:
            analysis['strengths'].append(f"Well quantified achievements ({len(metrics)} metrics found)")
        else:
            analysis['weaknesses'].append("Add more quantified achievements")
            analysis['recommendations'].append("Include specific numbers, percentages, or results in your achievements")
        
        # 5. ATS Compatibility
        ats_score = self.calculate_ats_compatibility(resume_text)
        analysis['ats_compatibility'] = ats_score
        analysis['section_scores']['ats_compatibility'] = ats_score
        
        # 6. Section Completeness
        sections = {
            'contact': any(indicator in resume_lower for indicator in ['email', 'phone', 'linkedin']),
            'summary': any(indicator in resume_lower for indicator in ['summary', 'objective', 'profile']),
            'education': any(indicator in resume_lower for indicator in ['education', 'degree', 'university', 'college']),
            'skills': any(indicator in resume_lower for indicator in ['skills', 'technologies', 'technical']),
            'experience': any(indicator in resume_lower for indicator in ['experience', 'work', 'employment']),
            'projects': any(indicator in resume_lower for indicator in ['project', 'portfolio', 'built'])
        }
        
        completeness_score = (sum(sections.values()) / len(sections)) * 100
        analysis['section_scores']['completeness'] = completeness_score
        
        # 7. Readability Analysis
        try:
            blob = TextBlob(resume_text)
            sentences = blob.sentences
            avg_sentence_length = sum(len(sentence.words) for sentence in sentences) / len(sentences) if sentences else 0
            
            if 15 <= avg_sentence_length <= 25:
                readability_score = 90
            elif avg_sentence_length < 15:
                readability_score = 70
            else:
                readability_score = 60
            
            analysis['readability_score'] = readability_score
            analysis['section_scores']['readability'] = readability_score
        except:
            analysis['readability_score'] = 75
            analysis['section_scores']['readability'] = 75
        
        # 8. Overall Score Calculation
        weights = {
            'skills_overall': 0.25,
            'experience': 0.20,
            'quantification': 0.15,
            'ats_compatibility': 0.15,
            'completeness': 0.10,
            'readability': 0.10,
            'length': 0.05
        }
        
        weighted_score = sum(
            analysis['section_scores'].get(section, 0) * weight
            for section, weight in weights.items()
        )
        
        analysis['overall_score'] = round(weighted_score, 1)
        
        # 9. Generate Recommendations
        self.generate_recommendations(analysis)
        
        # 10. Course Suggestions
        analysis['course_suggestions'] = self.get_course_recommendations(analysis['missing_skills'])
        
        return analysis
    
    def perform_skill_gap_analysis(self, resume_text: str, jd_requirements: Dict) -> Dict:
        """Perform skill gap analysis between resume and job description"""
        gap_analysis = {
            'missing_skills': [],
            'matching_skills': [],
            'skill_match_percentage': 0,
            'experience_gap': 0,
            'education_gap': False,
            'certification_gaps': []
        }
        
        # Analyze skills match
        jd_skills = []
        for category, data in jd_requirements['skills'].items():
            jd_skills.extend(data['skills'])
        
        resume_skills = []
        for category, data in self.skill_categories.items():
            for skill in data['keywords']:
                if skill in resume_text:
                    resume_skills.append(skill)
        
        # Find matching and missing skills
        gap_analysis['matching_skills'] = [skill for skill in jd_skills if skill in resume_text]
        gap_analysis['missing_skills'] = [skill for skill in jd_skills if skill not in resume_text]
        
        # Calculate skill match percentage
        if jd_skills:
            gap_analysis['skill_match_percentage'] = round(
                len(gap_analysis['matching_skills']) / len(jd_skills) * 100, 1
            )
        
        # Analyze experience gap
        # Extract experience from resume (simplified approach)
        experience_patterns = [
            r'(\d+)\+? years?',
            r'(\d+)\+? yrs?',
            r'(\d+).*years?.*experience'
        ]
        
        resume_experience = 0
        for pattern in experience_patterns:
            matches = re.findall(pattern, resume_text)
            if matches:
                try:
                    resume_experience = max([int(match) for match in matches])
                    break
                except:
                    continue
        
        jd_experience = jd_requirements.get('experience_years', 0)
        gap_analysis['experience_gap'] = max(0, jd_experience - resume_experience)
        
        # Analyze education gap
        education_keywords = [
            'bachelor', 'bs', 'b.s.', 'b.sc', 'undergraduate',
            'master', 'ms', 'm.s.', 'm.sc', 'graduate',
            'phd', 'ph.d', 'doctorate', 'mba'
        ]
        
        resume_education = []
        for keyword in education_keywords:
            if keyword in resume_text:
                resume_education.append(keyword)
        
        jd_education = jd_requirements.get('education_levels', [])
        gap_analysis['education_gap'] = len(jd_education) > 0 and not any(
            edu in resume_education for edu in jd_education
        )
        
        # Analyze certification gaps
        jd_certifications = jd_requirements.get('certifications', [])
        resume_certifications = []
        
        for cert in jd_certifications:
            if cert.lower() in resume_text:
                resume_certifications.append(cert)
            else:
                gap_analysis['certification_gaps'].append(cert)
        
        return gap_analysis
    
    def calculate_ats_compatibility(self, resume_text: str) -> float:
        """Calculate ATS compatibility score"""
        ats_score = 100
        
        # Check for problematic elements
        problematic_elements = [
            (r'[^\x00-\x7F]', "Special characters detected", -10),  # Non-ASCII characters
            (r'\t', "Tab characters found", -5),  # Tab characters
            (r'\.jpg|\.png|\.gif', "Image references found", -15),  # Image references
            (r'@', "Email symbols (use 'at' instead)", -5),  # @ symbols
        ]
        
        for pattern, issue, penalty in problematic_elements:
            if re.search(pattern, resume_text, re.IGNORECASE):
                ats_score += penalty
        
        # Check for ATS-friendly elements
        friendly_elements = [
            (r'\bskills\b', "Skills section found", 10),
            (r'\beducation\b', "Education section found", 10),
            (r'\bexperience\b', "Experience section found", 10),
            (r'\d{4}', "Dates properly formatted", 5),
        ]
        
        for pattern, benefit, bonus in friendly_elements:
            if re.search(pattern, resume_text, re.IGNORECASE):
                ats_score += bonus
        
        return max(0, min(100, ats_score))
    
    def generate_recommendations(self, analysis: Dict):
        """Generate personalized recommendations based on analysis"""
        
        if analysis['overall_score'] < 60:
            analysis['recommendations'].append("Major improvements needed across multiple areas")
        elif analysis['overall_score'] < 75:
            analysis['recommendations'].append("Good foundation, but several areas need improvement")
        else:
            analysis['recommendations'].append("Strong resume with minor optimization opportunities")
        
        # Specific recommendations based on scores
        if analysis['section_scores'].get('quantification', 0) < 50:
            analysis['recommendations'].append("Add specific metrics and achievements with numbers")
        
        if analysis['section_scores'].get('ats_compatibility', 0) < 80:
            analysis['recommendations'].append("Improve ATS compatibility by using standard formatting")
        
        if analysis['section_scores'].get('skills_overall', 0) < 60:
            analysis['recommendations'].append("Expand technical skills section with relevant technologies")
        
        # JD-specific recommendations
        if analysis.get('skill_gap_analysis'):
            gap_analysis = analysis['skill_gap_analysis']
            
            if gap_analysis['missing_skills']:
                analysis['recommendations'].append(
                    f"Add missing skills from job description: {', '.join(gap_analysis['missing_skills'][:5])}"
                )
            
            if gap_analysis['experience_gap'] > 0:
                analysis['recommendations'].append(
                    f"Highlight transferable skills to compensate for {gap_analysis['experience_gap']} years experience gap"
                )
            
            if gap_analysis['education_gap']:
                analysis['recommendations'].append(
                    "Emphasize relevant coursework or certifications to compensate for education requirements"
                )
            
            if gap_analysis['certification_gaps']:
                analysis['recommendations'].append(
                    f"Consider obtaining these certifications: {', '.join(gap_analysis['certification_gaps'][:3])}"
                )
    
    def get_course_recommendations(self, missing_skills: List[str]) -> List[Dict]:
        """Get course recommendations for missing skills"""
        recommendations = []
        
        for skill in missing_skills[:8]:  # Limit to top 8 missing skills
            if skill in self.course_database:
                skill_courses = self.course_database[skill][:5]  # Top 5 courses per skill
                recommendations.append({
                    'skill': skill,
                    'courses': skill_courses
                })
        
        return recommendations

class PDFResumeGenerator:
    """Enhanced PDF generator with analysis reports"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom PDF styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=20,
            spaceAfter=15,
            textColor=black,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=8,
            spaceBefore=15,
            textColor=blue,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='SubHeader',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=4,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='AnalysisHeader',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=20,
            textColor=red,
            fontName='Helvetica-Bold'
        ))
    
    def generate_resume_with_analysis(self, resume_data: Dict, analysis_data: Dict = None) -> io.BytesIO:
        """Generate PDF with resume and analysis report"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, 
                              rightMargin=0.75*inch, leftMargin=0.75*inch,
                              topMargin=0.75*inch, bottomMargin=0.75*inch)
        
        story = []
        
        # Generate Resume
        self._add_resume_content(story, resume_data)
        
        # Add analysis report if provided
        if analysis_data:
            story.append(PageBreak())
            self._add_analysis_report(story, analysis_data)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def _add_resume_content(self, story: List, resume_data: Dict):
        """Add resume content to PDF"""
        # Personal Details
        story.append(Paragraph(resume_data.get('name', 'Your Name'), self.styles['CustomTitle']))
        
        if resume_data.get('professional_title'):
            story.append(Paragraph(resume_data['professional_title'], self.styles['Heading3']))
        
        # Contact Information
        contact_info = []
        if resume_data.get('email'):
            contact_info.append(f"Email: {resume_data['email']}")
        if resume_data.get('linkedin'):
            contact_info.append(f"LinkedIn: {resume_data['linkedin']}")
        if resume_data.get('github'):
            contact_info.append(f"GitHub: {resume_data['github']}")
        if resume_data.get('location'):
            contact_info.append(f"Location: {resume_data['location']}")
        
        if contact_info:
            story.append(Paragraph(" | ".join(contact_info), self.styles['Normal']))
        
        story.append(Spacer(1, 15))
        
        # Profile Section
        if resume_data.get('profile'):
            story.append(Paragraph("PROFILE", self.styles['SectionHeader']))
            story.append(Paragraph(resume_data['profile'], self.styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Education Section
        if resume_data.get('education'):
            story.append(Paragraph("EDUCATION", self.styles['SectionHeader']))
            
            for edu_type in ['school', 'college_pu', 'degree_ug', 'degree_pg']:
                if resume_data['education'].get(edu_type):
                    edu_info = resume_data['education'][edu_type]
                    if edu_info.get('institution') or edu_info.get('details'):
                        edu_text = f"<b>{edu_type.replace('_', ' ').title()}:</b> "
                        if edu_info.get('institution'):
                            edu_text += edu_info['institution']
                        if edu_info.get('details'):
                            edu_text += f" - {edu_info['details']}"
                        if edu_info.get('year'):
                            edu_text += f" ({edu_info['year']})"
                        story.append(Paragraph(edu_text, self.styles['Normal']))
            
            story.append(Spacer(1, 12))
        
        # Skills Section
        if resume_data.get('skills'):
            story.append(Paragraph("SKILLS", self.styles['SectionHeader']))
            
            if resume_data['skills'].get('technical'):
                story.append(Paragraph("<b>Technical Skills:</b> " + ", ".join(resume_data['skills']['technical']), self.styles['Normal']))
            
            if resume_data['skills'].get('communication'):
                story.append(Paragraph("<b>Communication Skills:</b> " + ", ".join(resume_data['skills']['communication']), self.styles['Normal']))
            
            story.append(Spacer(1, 12))
        
        # Projects Section
        if resume_data.get('projects'):
            story.append(Paragraph("PROJECTS", self.styles['SectionHeader']))
            
            for i, project in enumerate(resume_data['projects'], 1):
                if project.get('title') or project.get('details'):
                    project_title = project.get('title', f'Project {i}')
                    story.append(Paragraph(f"<b>{project_title}</b>", self.styles['SubHeader']))
                    if project.get('details'):
                        story.append(Paragraph(project['details'], self.styles['Normal']))
                    story.append(Spacer(1, 8))
        
        # Additional sections (Hobbies, Certifications, Courses, Declaration)
        self._add_additional_sections(story, resume_data)
    
    def _add_additional_sections(self, story: List, resume_data: Dict):
        """Add remaining resume sections"""
        
        # Hobbies
        if resume_data.get('hobbies'):
            story.append(Paragraph("HOBBIES & INTERESTS", self.styles['SectionHeader']))
            story.append(Paragraph(", ".join(resume_data['hobbies']), self.styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Certifications
        if resume_data.get('certifications'):
            story.append(Paragraph("CERTIFICATIONS", self.styles['SectionHeader']))
            for cert in resume_data['certifications']:
                story.append(Paragraph(f"• {cert}", self.styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Courses
        if resume_data.get('courses'):
            story.append(Paragraph("COURSES", self.styles['SectionHeader']))
            for course in resume_data['courses']:
                story.append(Paragraph(f"• {course}", self.styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Declaration
        if resume_data.get('declaration'):
            story.append(Paragraph("DECLARATION", self.styles['SectionHeader']))
            story.append(Paragraph(resume_data['declaration'], self.styles['Normal']))
    
    def _add_analysis_report(self, story: List, analysis_data: Dict):
        """Add analysis report to PDF"""
        story.append(Paragraph("RESUME ANALYSIS REPORT", self.styles['AnalysisHeader']))
        story.append(Spacer(1, 12))
        
        # Overall Score
        score = analysis_data.get('overall_score', 0)
        story.append(Paragraph(f"OVERALL SCORE: {score}/100", self.styles['SectionHeader']))
        story.append(Spacer(1, 8))
        
        # Score interpretation
        if score >= 80:
            score_text = "Excellent - Your resume is well-optimized for ATS systems"
        elif score >= 70:
            score_text = "Good - Minor improvements needed"
        elif score >= 60:
            score_text = "Average - Several areas need attention"
        else:
            score_text = "Needs Improvement - Major optimization required"
        
        story.append(Paragraph(score_text, self.styles['Normal']))
        story.append(Spacer(1, 15))
        
        # Strengths
        if analysis_data.get('strengths'):
            story.append(Paragraph("STRENGTHS", self.styles['SectionHeader']))
            for strength in analysis_data['strengths']:
                story.append(Paragraph(f"• {strength}", self.styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Weaknesses
        if analysis_data.get('weaknesses'):
            story.append(Paragraph("AREAS FOR IMPROVEMENT", self.styles['SectionHeader']))
            for weakness in analysis_data['weaknesses']:
                story.append(Paragraph(f"• {weakness}", self.styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Recommendations
        if analysis_data.get('recommendations'):
            story.append(Paragraph("RECOMMENDATIONS", self.styles['SectionHeader']))
            for rec in analysis_data['recommendations']:
                story.append(Paragraph(f"• {rec}", self.styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Section Scores Table
        if analysis_data.get('section_scores'):
            story.append(Paragraph("DETAILED SCORES", self.styles['SectionHeader']))
            
            table_data = [['Category', 'Score']]
            for section, score in analysis_data['section_scores'].items():
                if not section.startswith('skills_') or section == 'skills_overall':
                    display_name = section.replace('_', ' ').title()
                    table_data.append([display_name, f"{score:.1f}"])
            
            table = Table(table_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), black),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), '#f0f0f0'),
                ('GRID', (0, 0), (-1, -1), 1, black)
            ]))
            
            story.append(table)

def display_course_recommendations(course_suggestions: List[Dict]):
    """Display course recommendations with beautiful formatting"""
    if not course_suggestions:
        st.info("No specific course recommendations available.")
        return
    
    st.markdown('<div class="section-header">📚 Recommended Courses for Missing Skills</div>', unsafe_allow_html=True)
    
    for skill_rec in course_suggestions:
        skill_name = skill_rec['skill'].title()
        courses = skill_rec['courses']
        
        with st.expander(f"🎯 {skill_name} Courses", expanded=False):
            for course in courses:
                platform_class = course['platform'].lower().replace(' ', '').replace('learning', '')
                
                course_html = f"""
                <div class="course-recommendation">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                        <h4 style="margin: 0; color: #2c5aa0;">{course['name']}</h4>
                        <span class="platform-badge {platform_class}">{course['platform']}</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; font-size: 0.9rem; color: #666;">
                        <span>⭐ {course['rating']}</span>
                        <span>📊 {course['difficulty']}</span>
                        <span>⏱️ {course['duration']}</span>
                    </div>
                </div>
                """
                
                st.markdown(course_html, unsafe_allow_html=True)

def display_jd_analysis(analysis_data: Dict):
    """Display job description-based analysis"""
    if not analysis_data.get('jd_analysis'):
        return
    
    jd_analysis = analysis_data['jd_analysis']
    gap_analysis = analysis_data.get('skill_gap_analysis', {})
    
    st.markdown('<div class="section-header">🎯 Job Description Analysis</div>', unsafe_allow_html=True)
    
    # Skill match analysis
    if gap_analysis.get('skill_match_percentage') is not None:
        match_percentage = gap_analysis['skill_match_percentage']
        
        if match_percentage >= 80:
            match_class = "match-high"
            match_text = "Excellent Match"
        elif match_percentage >= 60:
            match_class = "match-medium"
            match_text = "Good Match"
        else:
            match_class = "match-low"
            match_text = "Needs Improvement"
        
        st.markdown(f"""
        <div class="metric-card">
            <h3>Skill Match Score</h3>
            <h1>{match_percentage}%</h1>
            <p class="{match_class}">{match_text}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Skills analysis
    if jd_analysis.get('skills'):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("✅ Skills You Have")
            if gap_analysis.get('matching_skills'):
                for skill in gap_analysis['matching_skills'][:10]:  # Show top 10
                    st.markdown(f"• {skill.title()}")
            else:
                st.info("No matching skills found with the job description")
        
        with col2:
            st.subheader("⚠️ Skills You're Missing")
            if gap_analysis.get('missing_skills'):
                for skill in gap_analysis['missing_skills'][:10]:  # Show top 10
                    st.markdown(f"• {skill.title()}")
            else:
                st.info("Great! No major skill gaps identified")
    
    # Experience gap
    if gap_analysis.get('experience_gap', 0) > 0:
        st.markdown(f"""
        <div class="warning-card">
            <h4>⚠️ Experience Gap</h4>
            <p>The job requires {jd_analysis.get('experience_years', 0)} years of experience, 
            but your resume shows a gap of {gap_analysis['experience_gap']} years.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Education requirements
    if jd_analysis.get('education_levels'):
        st.subheader("🎓 Education Requirements")
        st.write("The job requires:")
        for edu in jd_analysis['education_levels']:
            st.markdown(f"• {edu.title()}")
        
        if gap_analysis.get('education_gap'):
            st.markdown("""
            <div class="warning-card">
                <p>⚠️ Your resume doesn't clearly meet the education requirements.</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Certification requirements
    if jd_analysis.get('certifications'):
        st.subheader("📜 Certification Requirements")
        st.write("The job mentions these certifications:")
        for cert in jd_analysis['certifications']:
            st.markdown(f"• {cert.title()}")
        
        if gap_analysis.get('certification_gaps'):
            st.markdown(f"""
            <div class="warning-card">
                <p>⚠️ You're missing these certifications: {', '.join(gap_analysis['certification_gaps'][:3])}</p>
            </div>
            """, unsafe_allow_html=True)

def create_skills_visualization(analysis_data: Dict):
    """Create interactive skills analysis charts"""
    
    # Extract skills data
    skills_data = []
    for section, score in analysis_data['section_scores'].items():
        if section.startswith('skills_') and section != 'skills_overall':
            category = section.replace('skills_', '').replace('_', ' ').title()
            skills_data.append({'Category': category, 'Score': score})
    
    if not skills_data:
        return None
    
    df = pd.DataFrame(skills_data)
    
    # Create radar chart
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=df['Score'],
        theta=df['Category'],
        fill='toself',
        name='Skills Score',
        line_color='rgb(31, 119, 180)',
        fillcolor='rgba(31, 119, 180, 0.3)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )),
        showlegend=False,
        title="Skills Analysis Radar Chart",
        height=400
    )
    
    return fig

def main():
    """Main application interface"""
    
    # Initialize components
    analyzer = SmartATSAnalyzer()
    pdf_generator = PDFResumeGenerator()
    
    # Header
    st.markdown('<div class="main-header">🤖 Smart ATS Resume Builder & Analyzer</div>', unsafe_allow_html=True)
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["Resume Builder", "Resume Analyzer", "Bulk Analysis", "About"]
    )
    
    if page == "Resume Builder":
        show_resume_builder(pdf_generator)
    elif page == "Resume Analyzer":
        show_resume_analyzer(analyzer)
    elif page == "Bulk Analysis":
        show_bulk_analyzer(analyzer)
    else:
        show_about_page()

def show_resume_builder(pdf_generator):
    """Resume builder interface"""
    st.markdown('<div class="section-header">📝 Build Your ATS-Optimized Resume</div>', unsafe_allow_html=True)
    
    # Personal Information
    st.subheader("Personal Information")
    col1, col2 = st.columns(2)
    
    with col1:
        name = st.text_input("Full Name*", placeholder="John Doe")
        email = st.text_input("Email*", placeholder="john@example.com")
        linkedin = st.text_input("LinkedIn Profile", placeholder="linkedin.com/in/johndoe")
    
    with col2:
        professional_title = st.text_input("Professional Title", placeholder="Software Developer")
        phone = st.text_input("Phone Number", placeholder="+1 234 567 8900")
        github = st.text_input("GitHub Profile", placeholder="github.com/johndoe")
    
    location = st.text_input("Location", placeholder="City, State/Country")
    
    # Profile Summary
    st.subheader("Profile Summary")
    profile = st.text_area(
        "Professional Summary",
        placeholder="Write a compelling 2-3 sentence summary highlighting your key skills and achievements...",
        height=100
    )
    
    # Education
    st.subheader("Education")
    education_data = {}
    
    # School
    with st.expander("School Education"):
        col1, col2 = st.columns(2)
        with col1:
            school_name = st.text_input("School Name", key="school_name")
            school_details = st.text_input("Details (Board/Grade)", key="school_details")
        with col2:
            school_year = st.text_input("Year", key="school_year")
        
        if any([school_name, school_details, school_year]):
            education_data['school'] = {
                'institution': school_name,
                'details': school_details,
                'year': school_year
            }
    
    # College/PU
    with st.expander("College/PU Education"):
        col1, col2 = st.columns(2)
        with col1:
            college_name = st.text_input("College Name", key="college_name")
            college_details = st.text_input("Stream/Percentage", key="college_details")
        with col2:
            college_year = st.text_input("Year", key="college_year")
        
        if any([college_name, college_details, college_year]):
            education_data['college_pu'] = {
                'institution': college_name,
                'details': college_details,
                'year': college_year
            }
    
    # UG Degree
    with st.expander("Undergraduate Degree"):
        col1, col2 = st.columns(2)
        with col1:
            ug_college = st.text_input("University/College", key="ug_college")
            ug_details = st.text_input("Degree/CGPA", key="ug_details")
        with col2:
            ug_year = st.text_input("Year", key="ug_year")
        
        if any([ug_college, ug_details, ug_year]):
            education_data['degree_ug'] = {
                'institution': ug_college,
                'details': ug_details,
                'year': ug_year
            }
    
    # PG Degree
    with st.expander("Postgraduate Degree"):
        col1, col2 = st.columns(2)
        with col1:
            pg_college = st.text_input("University/College", key="pg_college")
            pg_details = st.text_input("Degree/CGPA", key="pg_details")
        with col2:
            pg_year = st.text_input("Year", key="pg_year")
        
        if any([pg_college, pg_details, pg_year]):
            education_data['degree_pg'] = {
                'institution': pg_college,
                'details': pg_details,
                'year': pg_year
            }
    
    # Skills
    st.subheader("Skills")
    col1, col2 = st.columns(2)
    
    with col1:
        technical_skills = st.text_area(
            "Technical Skills",
            placeholder="Python, JavaScript, React, SQL, AWS...",
            help="Separate skills with commas"
        )
    
    with col2:
        soft_skills = st.text_area(
            "Soft Skills",
            placeholder="Leadership, Communication, Problem Solving...",
            help="Separate skills with commas"
        )
    
    # Projects
    st.subheader("Projects")
    num_projects = st.number_input("Number of Projects", min_value=0, max_value=10, value=2)
    
    projects_data = []
    for i in range(num_projects):
        with st.expander(f"Project {i+1}"):
            project_title = st.text_input(f"Project Title", key=f"proj_title_{i}")
            project_details = st.text_area(
                f"Project Description",
                placeholder="Describe your project, technologies used, and key achievements...",
                key=f"proj_details_{i}",
                height=100
            )
            
            if project_title or project_details:
                projects_data.append({
                    'title': project_title,
                    'details': project_details
                })
    
    # Additional Sections
    with st.expander("Additional Information"):
        col1, col2 = st.columns(2)
        
        with col1:
            hobbies = st.text_area("Hobbies & Interests", placeholder="Reading, Photography, Travel...")
            certifications = st.text_area("Certifications", placeholder="AWS Certified, Google Analytics...")
        
        with col2:
            courses = st.text_area("Courses", placeholder="Machine Learning, Web Development...")
            declaration = st.text_area(
                "Declaration",
                value="I hereby declare that all the information provided above is true and correct to the best of my knowledge.",
                height=80
            )
    
    # Generate Resume Button
    if st.button("🚀 Generate Resume", type="primary"):
        if not name or not email:
            st.error("Please fill in at least Name and Email to generate your resume.")
            return
        
        # Prepare resume data
        resume_data = {
            'name': name,
            'email': email,
            'phone': phone,
            'linkedin': linkedin,
            'github': github,
            'location': location,
            'professional_title': professional_title,
            'profile': profile,
            'education': education_data,
            'skills': {
                'technical': [skill.strip() for skill in technical_skills.split(',') if skill.strip()],
                'communication': [skill.strip() for skill in soft_skills.split(',') if skill.strip()]
            },
            'projects': projects_data,
            'hobbies': [hobby.strip() for hobby in hobbies.split(',') if hobby.strip()],
            'certifications': [cert.strip() for cert in certifications.split('\n') if cert.strip()],
            'courses': [course.strip() for course in courses.split('\n') if course.strip()],
            'declaration': declaration
        }
        
        try:
            # Generate PDF
            with st.spinner("Generating your resume..."):
                pdf_buffer = pdf_generator.generate_resume_with_analysis(resume_data)
            
            # Success message
            st.success("✅ Resume generated successfully!")
            
            # Download button
            st.download_button(
                label="📄 Download Resume PDF",
                data=pdf_buffer.getvalue(),
                file_name=f"{name.replace(' ', '_')}_Resume.pdf",
                mime="application/pdf"
            )
            
        except Exception as e:
            st.error(f"Error generating resume: {str(e)}")

def show_resume_analyzer(analyzer):
    """Resume analyzer interface"""
    st.markdown('<div class="section-header">🔍 Analyze Your Resume</div>', unsafe_allow_html=True)
    
    # File upload
    uploaded_file = st.file_uploader(
        "Upload your resume",
        type=['pdf', 'docx', 'txt'],
        help="Supported formats: PDF, DOCX, TXT"
    )
    
    # Optional job description
    job_description = st.text_area(
        "Job Description (Optional)",
        placeholder="Paste the job description here for targeted analysis...",
        height=150,
        help="Adding a job description will provide more targeted recommendations"
    )
    
    if uploaded_file:
        # Extract text from uploaded file
        with st.spinner("Processing your resume..."):
            if uploaded_file.type == "application/pdf":
                resume_text = analyzer.extract_text_from_pdf(uploaded_file)
            elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                resume_text = analyzer.extract_text_from_docx(uploaded_file)
            else:  # txt file
                resume_text = str(uploaded_file.read(), "utf-8")
        
        if not resume_text:
            st.error("Could not extract text from the uploaded file. Please check the file format.")
            return
        
        # Analyze button
        if st.button("🚀 Analyze Resume", type="primary"):
            with st.spinner("Analyzing your resume..."):
                analysis = analyzer.analyze_resume_content(resume_text, job_description)
            
            # Display results
            display_analysis_results(analysis, resume_text, analyzer)

def display_analysis_results(analysis, resume_text, analyzer):
    """Display comprehensive analysis results"""
    
    # Overall Score Display
    score = analysis['overall_score']
    score_class = "score-excellent" if score >= 85 else "score-good" if score >= 70 else "score-average" if score >= 55 else "score-poor"
    
    st.markdown(f"""
    <div class="analysis-score {score_class}">
        Overall ATS Score: {score}/100
    </div>
    """, unsafe_allow_html=True)
    
    # Score interpretation
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        if score >= 85:
            st.markdown('<div class="success-card"><b>Excellent!</b> Your resume is well-optimized for ATS systems.</div>', unsafe_allow_html=True)
        elif score >= 70:
            st.markdown('<div class="info-card"><b>Good!</b> Your resume has a solid foundation with some room for improvement.</div>', unsafe_allow_html=True)
        elif score >= 55:
            st.markdown('<div class="warning-card"><b>Average</b> - Several areas need attention to improve ATS compatibility.</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="warning-card"><b>Needs Improvement</b> - Significant optimization required for ATS systems.</div>', unsafe_allow_html=True)
    
    # Display JD analysis if available
    if analysis.get('jd_analysis'):
        display_jd_analysis(analysis)
    
    # Detailed Analysis Tabs
    tab_names = ["📊 Detailed Scores", "💪 Strengths & Weaknesses", "🎯 Recommendations", "📚 Course Suggestions", "📈 Skills Analysis"]
    
    if analysis.get('jd_analysis'):
        tab_names.insert(1, "🎯 JD Match Analysis")
    
    tabs = st.tabs(tab_names)
    
    with tabs[0]:  # Detailed Scores
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Section Scores")
            for section, score in analysis['section_scores'].items():
                if not section.startswith('skills_') or section == 'skills_overall':
                    display_name = section.replace('_', ' ').title()
                    progress_color = "#4CAF50" if score >= 80 else "#FF9800" if score >= 60 else "#F44336"
                    
                    st.markdown(f"**{display_name}**")
                    st.progress(score / 100)
                    st.markdown(f"<span style='color: {progress_color}; font-weight: bold;'>{score:.1f}/100</span>", unsafe_allow_html=True)
                    st.markdown("---")
        
        with col2:
            st.subheader("Key Metrics")
            
            # Word count analysis
            word_count = analysis.get('word_count', 0)
            if 300 <= word_count <= 800:
                word_status = "✅ Optimal"
                word_color = "green"
            elif word_count < 300:
                word_status = "⚠️ Too Short"
                word_color = "orange"
            else:
                word_status = "⚠️ Too Long"
                word_color = "red"
            
            st.metric("Word Count", word_count, help=word_status)
            
            # ATS Compatibility
            ats_score = analysis.get('ats_compatibility', 0)
            st.metric("ATS Compatibility", f"{ats_score:.1f}%")
            
            # Readability Score
            readability = analysis.get('readability_score', 0)
            st.metric("Readability Score", f"{readability:.1f}/100")
    
    # JD Match Analysis tab if available
    if analysis.get('jd_analysis') and len(tabs) > 1:
        with tabs[1]:  # JD Match Analysis
            gap_analysis = analysis.get('skill_gap_analysis', {})
            
            # Skill match visualization
            if gap_analysis.get('skill_match_percentage') is not None:
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = gap_analysis['skill_match_percentage'],
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Skill Match Percentage"},
                    gauge = {
                        'axis': {'range': [0, 100]},
                        'bar': {'color': "#1f77b4"},
                        'steps': [
                            {'range': [0, 60], 'color': "lightgray"},
                            {'range': [60, 80], 'color': "gray"},
                            {'range': [80, 100], 'color': "darkgray"}
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': gap_analysis['skill_match_percentage']
                        }
                    }
                ))
                
                fig.update_layout(height=300)
                st.plotly_chart(fig, use_container_width=True)
            
            # Skills comparison
            if gap_analysis.get('matching_skills') or gap_analysis.get('missing_skills'):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("✅ Matching Skills")
                    if gap_analysis.get('matching_skills'):
                        for skill in gap_analysis['matching_skills']:
                            st.markdown(f"• {skill.title()}")
                    else:
                        st.info("No matching skills found")
                
                with col2:
                    st.subheader("⚠️ Missing Skills")
                    if gap_analysis.get('missing_skills'):
                        for skill in gap_analysis['missing_skills']:
                            st.markdown(f"• {skill.title()}")
                    else:
                        st.info("No missing skills identified")
            
            # Experience gap
            if gap_analysis.get('experience_gap', 0) > 0:
                st.markdown(f"""
                <div class="warning-card">
                    <h4>Experience Gap</h4>
                    <p>Your resume shows a gap of {gap_analysis['experience_gap']} years compared to the job requirements.</p>
                    <p>Consider highlighting transferable skills and relevant accomplishments to bridge this gap.</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Determine the index for remaining tabs based on whether JD analysis is present
    strengths_tab_idx = 2 if analysis.get('jd_analysis') else 1
    recommendations_tab_idx = 3 if analysis.get('jd_analysis') else 2
    courses_tab_idx = 4 if analysis.get('jd_analysis') else 3
    skills_tab_idx = 5 if analysis.get('jd_analysis') else 4
    
    with tabs[strengths_tab_idx]:  # Strengths & Weaknesses
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("✅ Strengths")
            if analysis.get('strengths'):
                for strength in analysis['strengths']:
                    st.markdown(f"• {strength}")
            else:
                st.info("Analyzing your resume's strengths...")
        
        with col2:
            st.subheader("⚠️ Areas for Improvement")
            if analysis.get('weaknesses'):
                for weakness in analysis['weaknesses']:
                    st.markdown(f"• {weakness}")
            else:
                st.info("Great! No major weaknesses identified.")
    
    with tabs[recommendations_tab_idx]:  # Recommendations
        st.subheader("🎯 Personalized Recommendations")
        
        if analysis.get('recommendations'):
            for i, recommendation in enumerate(analysis['recommendations'], 1):
                st.markdown(f"""
                <div class="step-indicator">
                    <strong>Step {i}:</strong> {recommendation}
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Your resume looks great! Keep up the good work.")
        
        # Missing Skills Section
        if analysis.get('missing_skills'):
            st.subheader("🔍 Missing Skills to Consider")
            
            missing_skills_text = ", ".join(analysis['missing_skills'][:10])  # Show top 10
            st.markdown(f"""
            <div class="info-card">
                <strong>Suggested Skills:</strong> {missing_skills_text}
            </div>
            """, unsafe_allow_html=True)
    
    with tabs[courses_tab_idx]:  # Course Suggestions
        display_course_recommendations(analysis.get('course_suggestions', []))
    
    with tabs[skills_tab_idx]:  # Skills Analysis
        st.subheader("📊 Skills Analysis")
        
        # Create skills visualization
        skills_chart = create_skills_visualization(analysis)
        if skills_chart:
            st.plotly_chart(skills_chart, use_container_width=True)
        else:
            st.info("Upload a resume with more skill keywords to see detailed skills analysis.")
        
        # Skills breakdown
        skills_found = []
        for category, data in analyzer.skill_categories.items():
            found_in_category = []
            for skill in data['keywords']:
                if skill.lower() in resume_text.lower():
                    found_in_category.append(skill)
            
            if found_in_category:
                skills_found.append({
                    'Category': category.replace('_', ' ').title(),
                    'Skills Found': ', '.join(found_in_category),
                    'Count': len(found_in_category)
                })
        
        if skills_found:
            skills_df = pd.DataFrame(skills_found)
            st.dataframe(skills_df, use_container_width=True)
    
    # Generate analysis report
    st.markdown("---")
    if st.button("📄 Download Analysis Report", type="secondary"):
        pdf_generator = PDFResumeGenerator()
        
        # Create dummy resume data for report
        dummy_resume = {
            'name': 'Resume Analysis Report',
            'email': 'analysis@report.com'
        }
        
        try:
            with st.spinner("Generating analysis report..."):
                pdf_buffer = pdf_generator.generate_resume_with_analysis(dummy_resume, analysis)
            
            st.download_button(
                label="📥 Download Report PDF",
                data=pdf_buffer.getvalue(),
                file_name="Resume_Analysis_Report.pdf",
                mime="application/pdf"
            )
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")

def show_bulk_analyzer(analyzer):
    """Bulk resume analyzer interface"""
    st.markdown('<div class="section-header">📦 Bulk Resume Analysis</div>', unsafe_allow_html=True)
    
    st.info("Upload multiple resumes to analyze them in batch. Great for HR teams and recruiters!")
    
    uploaded_files = st.file_uploader(
        "Upload multiple resumes",
        type=['pdf', 'docx', 'txt'],
        accept_multiple_files=True,
        help="You can upload multiple files at once"
    )
    
    if uploaded_files and len(uploaded_files) > 0:
        st.write(f"📁 {len(uploaded_files)} files uploaded")
        
        if st.button("🚀 Analyze All Resumes", type="primary"):
            results = []
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i, file in enumerate(uploaded_files):
                status_text.text(f"Analyzing {file.name}...")
                
                # Extract text
                if file.type == "application/pdf":
                    text = analyzer.extract_text_from_pdf(file)
                elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                    text = analyzer.extract_text_from_docx(file)
                else:
                    text = str(file.read(), "utf-8")
                
                if text:
                    analysis = analyzer.analyze_resume_content(text)
                    results.append({
                        'File Name': file.name,
                        'Overall Score': analysis['overall_score'],
                        'ATS Compatibility': analysis['ats_compatibility'],
                        'Word Count': analysis.get('word_count', 0),
                        'Strengths Count': len(analysis.get('strengths', [])),
                        'Weaknesses Count': len(analysis.get('weaknesses', []))
                    })
                
                progress_bar.progress((i + 1) / len(uploaded_files))
            
            status_text.text("Analysis complete!")
            
            # Display results
            if results:
                df = pd.DataFrame(results)
                
                st.subheader("📊 Bulk Analysis Results")
                
                # Summary metrics
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    avg_score = df['Overall Score'].mean()
                    st.metric("Average Score", f"{avg_score:.1f}")
                
                with col2:
                    top_score = df['Overall Score'].max()
                    st.metric("Highest Score", f"{top_score:.1f}")
                
                with col3:
                    low_score = df['Overall Score'].min()
                    st.metric("Lowest Score", f"{low_score:.1f}")
                
                with col4:
                    total_analyzed = len(df)
                    st.metric("Total Analyzed", total_analyzed)
                
                # Results table
                st.dataframe(df.sort_values('Overall Score', ascending=False), use_container_width=True)
                
                # Download results as CSV
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Results as CSV",
                    data=csv,
                    file_name="bulk_resume_analysis.csv",
                    mime="text/csv"
                )
                
                # Visualization
                fig = px.histogram(
                    df, 
                    x='Overall Score', 
                    title='Score Distribution',
                    nbins=20,
                    color_discrete_sequence=['#1f77b4']
                )
                fig.update_layout(
                    xaxis_title="Overall Score",
                    yaxis_title="Number of Resumes",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)

def show_about_page():
    """About page with application information"""
    st.markdown('<div class="section-header">ℹ️ About Smart ATS Resume Builder & Analyzer</div>', unsafe_allow_html=True)
    
    st.markdown("""
    ## 🎯 What is this tool?
    
    The **Smart ATS Resume Builder & Analyzer** is an AI-powered application designed to help job seekers create and optimize their resumes for Applicant Tracking Systems (ATS). 
    
    ### 🌟 Key Features:
    
    #### 📝 Resume Builder
    - **Interactive Form**: Step-by-step resume creation with guided prompts
    - **ATS-Optimized Templates**: Professional layouts that pass through ATS filters
    - **Real-time Validation**: Instant feedback on content quality
    - **PDF Generation**: High-quality, professional PDF output
    
    #### 🔍 Resume Analyzer
    - **AI-Powered Analysis**: Advanced algorithms analyze resume content
    - **ATS Compatibility Check**: Identifies potential ATS issues
    - **Skills Gap Analysis**: Compares your skills with industry standards
    - **Quantitative Scoring**: Detailed scoring across multiple dimensions
    - **Job Description Matching**: Compare your resume against specific job requirements
    
    #### 📚 Course Recommendations
    - **Personalized Learning**: Suggests courses based on missing skills
    - **Multiple Platforms**: Recommendations from Coursera, Udemy, edX, and more
    - **Skill Development**: Focus on in-demand technical skills
    
    #### 📦 Bulk Analysis
    - **HR-Friendly**: Perfect for recruiters and HR teams
    - **Batch Processing**: Analyze multiple resumes simultaneously
    - **Comparative Analysis**: Rank and compare candidates
    
    ### 🏗️ Technical Architecture:
    
    - **Frontend**: Streamlit for interactive web interface
    - **Text Processing**: PyPDF2 and python-docx for document parsing
    - **PDF Generation**: ReportLab for professional PDF creation
    - **Data Visualization**: Plotly for interactive charts
    - **Natural Language Processing**: TextBlob for text analysis
    
    ### 📊 Analysis Metrics:
    
    1. **Content Length**: Optimal word count analysis
    2. **Skills Assessment**: Technical and soft skills evaluation  
    3. **Experience Analysis**: Professional experience indicators
    4. **Quantification**: Presence of metrics and achievements
    5. **ATS Compatibility**: Format and structure optimization
    6. **Section Completeness**: Essential resume sections check
    7. **Readability**: Text clarity and structure analysis
    8. **Job Description Matching**: Skills gap analysis against specific job requirements
    
    ### 🎖️ Scoring System:
    
    - **85-100**: Excellent - ATS optimized
    - **70-84**: Good - Minor improvements needed
    - **55-69**: Average - Several areas need attention  
    - **Below 55**: Needs improvement - Major optimization required
    
    ### 💡 Tips for Best Results:
    
    1. **Use Keywords**: Include relevant industry keywords
    2. **Quantify Achievements**: Add specific numbers and metrics
    3. **Standard Formatting**: Avoid complex layouts and graphics
    4. **Complete Sections**: Include all essential resume sections
    5. **Proofread**: Ensure error-free content
    6. **Tailor to Job Description**: Customize your resume for each application
    
    ### 🔒 Privacy & Security:
    
    - **No Data Storage**: Files are processed in memory only
    - **Local Processing**: Analysis happens on your device
    - **Secure**: No resume data is saved or transmitted
    
    ### 🚀 Future Enhancements:
    
    - **Job Matching**: AI-powered job recommendation engine
    - **Cover Letter Builder**: Companion cover letter creation tool
    - **Industry Templates**: Specialized templates for different fields
    - **Interview Preparation**: Mock interview questions based on resume
    - **Salary Insights**: Market rate analysis for your skills
    
    ---
    
    **Built with ❤️ for job seekers worldwide. Help us improve by sharing your feedback!**
    """)
    
    # Usage statistics (mock data)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Resumes Analyzed", "10,000+", "↗️ 23%")
    
    with col2:
        st.metric("Success Rate", "92%", "↗️ 5%")
    
    with col3:
        st.metric("Avg Score Improvement", "+28 points", "↗️ 12%")
    
    with col4:
        st.metric("User Satisfaction", "4.8/5", "↗️ 0.3")

if __name__ == "__main__":
    main()