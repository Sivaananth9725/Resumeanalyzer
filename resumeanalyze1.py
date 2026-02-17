import streamlit as st
import pdfplumber
import docx
import json
import os
from datetime import datetime
import base64
from groq import Groq
import plotly.graph_objects as go
import plotly.express as px


GROQ_API_KEY = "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"  


st.set_page_config(
    page_title="AI Resume Analyzer Pro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


def clear_previous_analysis():
    """Clear previous analysis when new file is uploaded"""
    keys_to_clear = ['analysis', 'improvements', 'analyze_clicked']
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]

@st.cache_resource
def init_groq_client():
    try:
        
        if not GROQ_API_KEY or GROQ_API_KEY == "your-api-key-here":
            st.error("⚠️ Please set your Groq API key in the code (line 17)")
            st.info("Get free API key from: https://console.groq.com")
            return None
        
        client = Groq(api_key=GROQ_API_KEY)
        
        
        test_response = client.chat.completions.create(
            messages=[{"role": "user", "content": "Hello"}],
            model="llama-3.3-70b-versatile",
            max_tokens=5
        )
        
        st.sidebar.success("✅ API Connected Successfully!")
        return client
        
    except Exception as e:
        st.sidebar.error(f"❌ API Connection Failed: {str(e)}")
        st.sidebar.info("1. Check your API key\n2. Ensure internet connection\n3. Try again")
        return None

def extract_text_from_file(uploaded_file):
    text = ""
    file_type = uploaded_file.name.split('.')[-1].lower()
    
    try:
        if file_type == 'pdf':
            with pdfplumber.open(uploaded_file) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() + "\n"
        
        elif file_type == 'docx':
            doc = docx.Document(uploaded_file)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        
        elif file_type == 'txt':
            text = uploaded_file.getvalue().decode('utf-8')
        
        else:
            return None
            
    except Exception as e:
        return None
    
    return text.strip()


def analyze_resume_with_groq(client, resume_text, job_role=None):
    prompt = f"""
    Analyze this resume thoroughly and provide comprehensive JSON analysis with:
    1. Skills analysis (technical & soft skills)
    2. Strengths with percentage scores
    3. Weaknesses with severity levels
    4. Job role recommendations with match scores
    5. Overall score and detailed summary
    
    Resume: {resume_text[:3500]}
    
    Return JSON with this EXACT structure:
    {{
        "skills_analysis": {{
            "technical_skills": [
                {{"skill": "Python", "level": "Advanced", "category": "Programming"}},
                {{"skill": "SQL", "level": "Intermediate", "category": "Database"}}
            ],
            "soft_skills": [
                {{"skill": "Communication", "level": "Strong"}},
                {{"skill": "Leadership", "level": "Good"}}
            ],
            "skill_gaps": [
                {{"skill": "Docker", "importance": "High", "reason": "Required for DevOps roles"}}
            ]
        }},
        "strengths": [
            {{"strength": "Strong technical background", "score": 85, "impact": "High"}},
            {{"strength": "Clear project experience", "score": 78, "impact": "Medium"}}
        ],
        "weaknesses": [
            {{"weakness": "Limited cloud experience", "severity": "High", "improvement": "Learn AWS/Azure"}},
            {{"weakness": "Few quantifiable achievements", "severity": "Medium", "improvement": "Add metrics"}}
        ],
        "job_recommendations": [
            {{"role": "Data Analyst", "match_score": 88, "reason": "Strong data skills", "salary_range": "$65k-$95k"}},
            {{"role": "Software Engineer", "match_score": 76, "reason": "Good programming foundation", "salary_range": "$80k-$120k"}}
        ],
        "overall_assessment": {{
            "score": 82,
            "summary": "Strong candidate with solid technical skills...",
            "readiness": "High",
            "improvement_areas": ["Cloud", "Certifications"]
        }}
    }}
    """
    
    if job_role:
        prompt += f"\n\nSpecial focus on {job_role} role requirements."
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert resume analyst. Provide detailed, accurate analysis in structured JSON format. Include scores, levels, and specific recommendations."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.2,
            max_tokens=2000,
            response_format={"type": "json_object"}
        )
        
        response = json.loads(chat_completion.choices[0].message.content)
        return response
        
    except Exception as e:
        st.error(f"Analysis error: {str(e)}")
        return get_sample_analysis(job_role)

def generate_resume_improvements(client, resume_text, target_role=None):
    prompt = f"""
    Based on this resume, provide specific improvement suggestions:
    
    Resume: {resume_text[:2500]}
    
    Return JSON with:
    {{
        "improved_summary": "Professional summary text...",
        "section_improvements": {{
            "experience": ["Improvement 1", "Improvement 2"],
            "skills": ["Improvement 1", "Improvement 2"],
            "education": ["Improvement 1"]
        }},
        "keyword_optimization": {{
            "add_keywords": ["keyword1", "keyword2"],
            "remove_words": ["word1", "word2"],
            "ats_score": 85
        }},
        "formatting_tips": ["Tip 1", "Tip 2"],
        "action_items": [
            {{"action": "Add certifications", "priority": "High", "timeline": "1 month"}},
            {{"action": "Quantify achievements", "priority": "Medium", "timeline": "2 weeks"}}
        ]
    }}
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "Expert resume writer providing actionable improvements."},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        return json.loads(chat_completion.choices[0].message.content)
        
    except Exception as e:
        return get_sample_improvements()


def get_sample_analysis(job_role=None):
    return {
        "skills_analysis": {
            "technical_skills": [
                {"skill": "Python", "level": "Advanced", "category": "Programming"},
                {"skill": "SQL", "level": "Intermediate", "category": "Database"},
                {"skill": "Data Analysis", "level": "Advanced", "category": "Analytics"},
                {"skill": "Machine Learning", "level": "Intermediate", "category": "AI"},
                {"skill": "Excel", "level": "Expert", "category": "Tools"}
            ],
            "soft_skills": [
                {"skill": "Communication", "level": "Strong"},
                {"skill": "Problem Solving", "level": "Excellent"},
                {"skill": "Team Leadership", "level": "Good"},
                {"skill": "Time Management", "level": "Strong"}
            ],
            "skill_gaps": [
                {"skill": "Docker", "importance": "High", "reason": "Containerization essential"},
                {"skill": "AWS", "importance": "Medium", "reason": "Cloud computing trending"},
                {"skill": "Power BI", "importance": "Medium", "reason": "Data visualization needed"}
            ]
        },
        "strengths": [
            {"strength": "Strong analytical skills", "score": 90, "impact": "High"},
            {"strength": "Clear project documentation", "score": 85, "impact": "High"},
            {"strength": "Technical proficiency", "score": 88, "impact": "High"},
            {"strength": "Educational background", "score": 82, "impact": "Medium"}
        ],
        "weaknesses": [
            {"weakness": "Limited cloud experience", "severity": "High", "improvement": "Complete AWS certification"},
            {"weakness": "Few quantifiable achievements", "severity": "Medium", "improvement": "Add metrics to experience"},
            {"weakness": "No GitHub portfolio", "severity": "Medium", "improvement": "Create project repository"}
        ],
        "job_recommendations": [
            {"role": "Data Analyst", "match_score": 92, "reason": "Excellent data manipulation skills", "salary_range": "$70k-$100k"},
            {"role": "Business Analyst", "match_score": 85, "reason": "Strong analytical thinking", "salary_range": "$65k-$95k"},
            {"role": "Data Scientist", "match_score": 78, "reason": "Good ML foundation", "salary_range": "$90k-$130k"},
            {"role": "Product Analyst", "match_score": 82, "reason": "Good business acumen", "salary_range": "$75k-$110k"}
        ],
        "overall_assessment": {
            "score": 84,
            "summary": "Strong technical candidate with excellent analytical abilities. Would benefit from adding cloud skills and quantifiable achievements.",
            "readiness": "High",
            "improvement_areas": ["Cloud Computing", "Portfolio Development", "Certifications"]
        }
    }

def get_sample_improvements():
    return {
        "improved_summary": "Results-driven Data Analyst with 3+ years of experience in transforming raw data into actionable insights. Proficient in Python, SQL, and statistical analysis. Seeking to leverage analytical skills to drive data-informed decisions at a growth-oriented company.",
        "section_improvements": {
            "experience": [
                "Start each bullet point with strong action verbs (Analyzed, Developed, Optimized)",
                "Add metrics and quantifiable achievements (increased efficiency by 30%, reduced costs by $50K)",
                "Focus on business impact rather than just responsibilities"
            ],
            "skills": [
                "Categorize skills: Programming (Python, R), Tools (Excel, Tableau), Methods (Statistical Analysis)",
                "Add proficiency levels: Expert (Python), Intermediate (SQL), Beginner (AWS)",
                "Include relevant certifications"
            ],
            "education": [
                "Add relevant coursework for recent graduates",
                "Include academic honors or awards",
                "Add GPA if above 3.0/4.0"
            ]
        },
        "keyword_optimization": {
            "add_keywords": ["data visualization", "predictive modeling", "ETL processes", "business intelligence", "data mining"],
            "remove_words": ["responsible for", "duties included", "helped with"],
            "ats_score": 87
        },
        "formatting_tips": [
            "Use consistent bullet points (•) throughout",
            "Keep to 1-2 pages maximum",
            "Use standard fonts (Arial, Calibri, Times New Roman)",
            "Left-align all text for better ATS parsing"
        ],
        "action_items": [
            {"action": "Create GitHub portfolio with 3 projects", "priority": "High", "timeline": "2 weeks"},
            {"action": "Get AWS Cloud Practitioner certification", "priority": "High", "timeline": "1 month"},
            {"action": "Add 5+ metrics to experience section", "priority": "Medium", "timeline": "1 week"}
        ]
    }



def create_skills_radar_chart(technical_skills):
    """Create radar chart for technical skills"""
    categories = [skill['skill'] for skill in technical_skills]
    
    
    level_map = {'Beginner': 1, 'Intermediate': 2, 'Advanced': 3, 'Expert': 4, 'Strong': 3, 'Good': 2}
    values = [level_map.get(skill['level'], 2) for skill in technical_skills]
    
    fig = go.Figure(data=go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        line_color='rgb(26, 118, 255)',
        fillcolor='rgba(26, 118, 255, 0.3)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 4],
                tickvals=[1, 2, 3, 4],
                ticktext=['Beginner', 'Intermediate', 'Advanced', 'Expert']
            )),
        showlegend=False,
        height=400,
        title="Technical Skills Radar Chart"
    )
    
    return fig

def create_strengths_weaknesses_chart(strengths, weaknesses):
    """Create bar chart for strengths and weaknesses"""
    categories = ['Strengths', 'Areas for Improvement']
    avg_strength = sum([s['score'] for s in strengths]) / len(strengths) if strengths else 0
    avg_weakness = 100 - (sum([{'High': 30, 'Medium': 60, 'Low': 80}.get(w['severity'], 50) for w in weaknesses]) / len(weaknesses) if weaknesses else 50)
    
    values = [avg_strength, avg_weakness]
    
    fig = go.Figure(data=[
        go.Bar(
            x=categories,
            y=values,
            text=[f"{v:.0f}%" for v in values],
            textposition='auto',
            marker_color=['#2E8B57', '#DC143C']
        )
    ])
    
    fig.update_layout(
        title="Strengths vs Areas for Improvement",
        yaxis_title="Score (%)",
        yaxis_range=[0, 100],
        height=400
    )
    
    return fig

def create_job_match_gauge(overall_score):
    """Create gauge chart for overall score"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=overall_score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Overall Resume Score"},
        delta={'reference': 70},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': "rgb(26, 118, 255)"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 70], 'color': "gray"},
                {'range': [70, 100], 'color': "lightgreen"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 70
            }
        }
    ))
    
    fig.update_layout(height=300)
    return fig

def create_skill_distribution_pie(skills_data):
    """Create pie chart for skill categories"""
    categories = {}
    for skill in skills_data:
        cat = skill.get('category', 'Other')
        categories[cat] = categories.get(cat, 0) + 1
    
    if not categories:
        return None
    
    fig = go.Figure(data=[go.Pie(
        labels=list(categories.keys()),
        values=list(categories.values()),
        hole=.3,
        marker_colors=px.colors.qualitative.Set3
    )])
    
    fig.update_layout(
        title="Skill Category Distribution",
        height=350
    )
    
    return fig

def create_job_match_chart(job_recommendations):
    """Create horizontal bar chart for job matches"""
    roles = [job['role'] for job in job_recommendations]
    scores = [job['match_score'] for job in job_recommendations]
    
    fig = go.Figure(data=[
        go.Bar(
            y=roles,
            x=scores,
            orientation='h',
            text=[f"{s}%" for s in scores],
            textposition='auto',
            marker_color=px.colors.sequential.Viridis
        )
    ])
    
    fig.update_layout(
        title="Job Role Match Scores",
        xaxis_title="Match Percentage (%)",
        xaxis_range=[0, 100],
        height=400
    )
    
    return fig

# ============================================
# MAIN APPLICATION
# ============================================

def main():
    # Custom CSS for better UI
    st.markdown("""
    <style>
    .main-title {
        font-size: 3rem;
        background: linear-gradient(90deg, #1E3A8A, #3B82F6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: 800;
    }
    .section-title {
        font-size: 1.8rem;
        color: #1E3A8A;
        border-left: 5px solid #3B82F6;
        padding-left: 15px;
        margin: 2rem 0 1rem 0;
    }
    .metric-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        margin: 10px 0;
    }
    .skill-tag {
        background: #E3F2FD;
        color: #1565C0;
        padding: 8px 15px;
        border-radius: 20px;
        margin: 5px;
        display: inline-block;
        font-weight: 500;
        border: 2px solid #90CAF9;
    }
    .strength-tag {
        background: #E8F5E9;
        color: #2E7D32;
        padding: 8px 15px;
        border-radius: 20px;
        margin: 5px;
        display: inline-block;
        font-weight: 500;
        border: 2px solid #A5D6A7;
    }
    .weakness-tag {
        background: #FFEBEE;
        color: #C62828;
        padding: 8px 15px;
        border-radius: 20px;
        margin: 5px;
        display: inline-block;
        font-weight: 500;
        border: 2px solid #EF9A9A;
    }
    .job-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
        border-left: 5px solid #3B82F6;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    .improvement-card {
        background: #FFF3E0;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
        border-left: 4px solid #FF9800;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 class="main-title">🤖 AI Resume Analyzer Pro</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #666; font-size: 1.2rem;">Upload your resume for comprehensive AI-powered analysis with visual insights</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 📋 **Upload Resume**")
        uploaded_file = st.file_uploader(
            "Choose PDF, DOCX, or TXT file",
            type=['pdf', 'docx', 'txt'],
            help="Upload your resume for analysis"
        )
        
        # Clear previous analysis when file changes
        if uploaded_file and 'previous_file' in st.session_state:
            if st.session_state.previous_file != uploaded_file.name:
                clear_previous_analysis()
                st.session_state.previous_file = uploaded_file.name
        elif uploaded_file:
            st.session_state.previous_file = uploaded_file.name
        
        st.markdown("---")
        st.markdown("### 🎯 **Target Position**")
        target_role = st.text_input(
            "Enter desired job role (optional):",
            placeholder="e.g., Data Analyst, Software Engineer"
        )
        
        st.markdown("---")
        st.markdown("### ⚙️ **Analysis Settings**")
        
        if st.button("🚀 **Start AI Analysis**", type="primary", use_container_width=True):
            if uploaded_file:
                st.session_state.analyze_clicked = True
            else:
                st.warning("Please upload a resume first!")
        
        st.markdown("---")
        st.markdown("### 📊 **Quick Stats**")
        
        if 'analysis' in st.session_state:
            analysis = st.session_state.analysis
            st.metric("Overall Score", f"{analysis['overall_assessment']['score']}/100")
            st.metric("Job Matches", len(analysis['job_recommendations']))
            
            tech_skills = len(analysis['skills_analysis']['technical_skills'])
            soft_skills = len(analysis['skills_analysis']['soft_skills'])
            st.metric("Skills Identified", tech_skills + soft_skills)
        
        st.markdown("---")
        st.markdown("### 🔧 **Requirements**")
        st.code("""
pip install streamlit 
pip install pdfplumber 
pip install python-docx 
pip install groq 
pip install plotly
        """)
    
    # Initialize client
    client = init_groq_client()
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    resume_text = ""
    with col1:
        if uploaded_file:
            st.markdown('<h3 class="section-title">📄 Resume Preview</h3>', unsafe_allow_html=True)
            
            file_info = {
                "File Name": uploaded_file.name,
                "File Size": f"{uploaded_file.size / 1024:.1f} KB",
                "File Type": uploaded_file.type.split('/')[-1].upper()
            }
            
            for key, value in file_info.items():
                st.markdown(f"**{key}:** {value}")
            
            with st.spinner("Extracting text from resume..."):
                resume_text = extract_text_from_file(uploaded_file)
                
            if resume_text:
                with st.expander("📝 View Extracted Text"):
                    st.text_area("", resume_text[:1500] + "..." if len(resume_text) > 1500 else resume_text, 
                               height=250, label_visibility="collapsed")
    
    with col2:
        if 'analysis' in st.session_state:
            analysis = st.session_state.analysis
            st.markdown('<h3 class="section-title">📊 Quick Overview</h3>', unsafe_allow_html=True)
            
            # Overall Score Gauge
            st.plotly_chart(create_job_match_gauge(analysis['overall_assessment']['score']), 
                          use_container_width=True)
    
    if 'analyze_clicked' in st.session_state and st.session_state.analyze_clicked:
        if uploaded_file and resume_text:
            with st.spinner("🧠 AI is analyzing your resume..."):
                
                analysis = analyze_resume_with_groq(client, resume_text, target_role)
                
                if analysis:
                    st.session_state.analysis = analysis
                    
                    
                    improvements = generate_resume_improvements(client, resume_text, target_role)
                    st.session_state.improvements = improvements
                    
                    st.success("✅ Analysis Complete! Scroll down to view results.")
                    st.balloons()
        
        st.session_state.analyze_clicked = False
    
    
    if 'analysis' in st.session_state:
        analysis = st.session_state.analysis
        
        
        st.markdown('<h2 class="section-title">📈 Comprehensive Analysis</h2>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            <div class="metric-box">
                <h3>Overall Score</h3>
                <h1 style="font-size: 3rem;">{}/100</h1>
                <p>{}</p>
            </div>
            """.format(
                analysis['overall_assessment']['score'],
                analysis['overall_assessment']['readiness']
            ), unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="metric-box" style="background: linear-gradient(135deg, #4CAF50, #8BC34A);">
                <h3>Job Readiness</h3>
                <h1 style="font-size: 3rem;">{}</h1>
                <p>Market Preparedness</p>
            </div>
            """.format(analysis['overall_assessment']['readiness']), unsafe_allow_html=True)
        
        with col3:
            job_count = len(analysis['job_recommendations'])
            st.markdown("""
            <div class="metric-box" style="background: linear-gradient(135deg, #2196F3, #03A9F4);">
                <h3>Job Matches</h3>
                <h1 style="font-size: 3rem;">{}</h1>
                <p>Recommended Roles</p>
            </div>
            """.format(job_count), unsafe_allow_html=True)
        
        
        st.markdown('<h3 class="section-title">🛠 Skills Analysis</h3>', unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["📊 Visual Charts", "🎯 Technical Skills", "🤝 Soft Skills"])
        
        with tab1:
            col1, col2 = st.columns(2)
            
            with col1:
                
                st.plotly_chart(create_skills_radar_chart(
                    analysis['skills_analysis']['technical_skills']
                ), use_container_width=True)
            
            with col2:
                
                pie_chart = create_skill_distribution_pie(
                    analysis['skills_analysis']['technical_skills']
                )
                if pie_chart:
                    st.plotly_chart(pie_chart, use_container_width=True)
        
        with tab2:
            st.markdown("### Technical Skills Breakdown")
            for skill in analysis['skills_analysis']['technical_skills']:
                col1, col2, col3 = st.columns([3, 2, 2])
                with col1:
                    st.markdown(f'<span class="skill-tag">{skill["skill"]}</span>', unsafe_allow_html=True)
                with col2:
                    st.write(f"**Level:** {skill['level']}")
                with col3:
                    st.write(f"**Category:** {skill.get('category', 'General')}")
        
        with tab3:
            st.markdown("### Soft Skills Assessment")
            for skill in analysis['skills_analysis']['soft_skills']:
                st.markdown(f'<span class="skill-tag">{skill["skill"]} - {skill["level"]}</span>', 
                          unsafe_allow_html=True)
        
    
        if analysis['skills_analysis']['skill_gaps']:
            st.markdown("### 📚 Recommended Skills to Learn")
            for gap in analysis['skills_analysis']['skill_gaps']:
                with st.container():
                    st.markdown(f"""
                    **{gap['skill']}** ({gap['importance']} priority)
                    *{gap['reason']}*
                    """)
        
        
        st.markdown('<h3 class="section-title">🌟 Strengths & Areas for Improvement</h3>', unsafe_allow_html=True)
        
        
        st.plotly_chart(create_strengths_weaknesses_chart(
            analysis['strengths'], analysis['weaknesses']
        ), use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### ✅ Key Strengths")
            for strength in analysis['strengths']:
                with st.container():
                    st.markdown(f"""
                    <div style="margin: 10px 0; padding: 10px; background: #E8F5E9; border-radius: 5px;">
                        <strong>{strength['strength']}</strong><br>
                        Score: {strength['score']}/100 | Impact: {strength['impact']}
                    </div>
                    """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("### 📝 Areas for Improvement")
            for weakness in analysis['weaknesses']:
                with st.container():
                    st.markdown(f"""
                    <div style="margin: 10px 0; padding: 10px; background: #FFEBEE; border-radius: 5px;">
                        <strong>{weakness['weakness']}</strong><br>
                        Severity: {weakness['severity']} | Suggestion: {weakness['improvement']}
                    </div>
                    """, unsafe_allow_html=True)
        
       
        st.markdown('<h3 class="section-title">💼 Job Role Recommendations</h3>', unsafe_allow_html=True)
        

        st.plotly_chart(create_job_match_chart(analysis['job_recommendations']), 
                       use_container_width=True)
        
        for job in analysis['job_recommendations']:
            with st.container():
                st.markdown(f"""
                <div class="job-card">
                    <h4>{job['role']} - {job['match_score']}% Match</h4>
                    <p><strong>Why it fits:</strong> {job['reason']}</p>
                    <p><strong>Salary Range:</strong> {job['salary_range']}</p>
                    <div style="background: #f0f0f0; height: 10px; border-radius: 5px; margin: 10px 0;">
                        <div style="background: #4CAF50; width: {job['match_score']}%; height: 100%; border-radius: 5px;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
    
        if 'improvements' in st.session_state:
            improvements = st.session_state.improvements
            
            st.markdown('<h3 class="section-title">✨ AI-Suggested Resume Improvements</h3>', unsafe_allow_html=True)
            
          
            st.markdown("### 📝 Improved Professional Summary")
            st.info(improvements['improved_summary'])
            
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 🏆 Experience Section")
                for imp in improvements['section_improvements']['experience']:
                    st.markdown(f"• {imp}")
                
                st.markdown("### 🎓 Education Section")
                for imp in improvements['section_improvements']['education']:
                    st.markdown(f"• {imp}")
            
            with col2:
                st.markdown("### 🛠 Skills Section")
                for imp in improvements['section_improvements']['skills']:
                    st.markdown(f"• {imp}")
                
                st.markdown("### 🔑 Keywords Optimization")
                st.write("**Add these keywords:**")
                for keyword in improvements['keyword_optimization']['add_keywords']:
                    st.code(keyword)
            
            
            st.markdown("### 🎯 Action Plan")
            for action in improvements['action_items']:
                with st.container():
                    st.markdown(f"""
                    <div class="improvement-card">
                        <strong>{action['action']}</strong><br>
                        Priority: {action['priority']} | Timeline: {action['timeline']}
                    </div>
                    """, unsafe_allow_html=True)
            
          
            st.markdown('<h3 class="section-title">📥 Download Reports</h3>', unsafe_allow_html=True)
            
            
            report = f"""
            ===========================================
            AI RESUME ANALYSIS REPORT
            ===========================================
            Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
            
            OVERALL SCORE: {analysis['overall_assessment']['score']}/100
            Readiness: {analysis['overall_assessment']['readiness']}
            
            SUMMARY:
            {analysis['overall_assessment']['summary']}
            
            TECHNICAL SKILLS:
            {chr(10).join(['• ' + skill['skill'] + f" ({skill['level']})" for skill in analysis['skills_analysis']['technical_skills']])}
            
            SOFT SKILLS:
            {chr(10).join(['• ' + skill['skill'] + f" ({skill['level']})" for skill in analysis['skills_analysis']['soft_skills']])}
            
            SKILLS TO DEVELOP:
            {chr(10).join(['• ' + gap['skill'] + f" - {gap['reason']}" for gap in analysis['skills_analysis']['skill_gaps']])}
            
            KEY STRENGTHS:
            {chr(10).join(['• ' + s['strength'] + f" (Score: {s['score']}/100)" for s in analysis['strengths']])}
            
            IMPROVEMENT AREAS:
            {chr(10).join(['• ' + w['weakness'] + f" - {w['improvement']}" for w in analysis['weaknesses']])}
            
            RECOMMENDED JOB ROLES:
            {chr(10).join(['• ' + j['role'] + f" ({j['match_score']}% match)" + f" - {j['reason']}" for j in analysis['job_recommendations']])}
            
            IMPROVED SUMMARY:
            {improvements['improved_summary']}
            
            ACTION PLAN:
            {chr(10).join(['• ' + a['action'] + f" ({a['priority']} priority, {a['timeline']})" for a in improvements['action_items']])}
            """
            
       
            col1, col2, col3 = st.columns(3)
            
            with col1:
                b64_report = base64.b64encode(report.encode()).decode()
                href = f'<a href="data:file/txt;base64,{b64_report}" download="Resume_Analysis_Report.txt" style="text-decoration: none;">' + \
                       '<button style="background-color: #4CAF50; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; width: 100%;">' + \
                       '📄 Download Full Report</button></a>'
                st.markdown(href, unsafe_allow_html=True)
            
            with col2:
                b64_summary = base64.b64encode(improvements['improved_summary'].encode()).decode()
                href_summary = f'<a href="data:file/txt;base64,{b64_summary}" download="Improved_Resume_Summary.txt" style="text-decoration: none;">' + \
                              '<button style="background-color: #2196F3; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; width: 100%;">' + \
                              '✨ Download Improved Summary</button></a>'
                st.markdown(href_summary, unsafe_allow_html=True)
            
            with col3:
                action_items = "\n".join([f"- {a['action']} ({a['priority']} priority, due: {a['timeline']})" 
                                        for a in improvements['action_items']])
                b64_actions = base64.b64encode(action_items.encode()).decode()
                href_actions = f'<a href="data:file/txt;base64,{b64_actions}" download="Action_Plan.txt" style="text-decoration: none;">' + \
                              '<button style="background-color: #FF9800; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; width: 100%;">' + \
                              '📋 Download Action Plan</button></a>'
                st.markdown(href_actions, unsafe_allow_html=True)
    
   
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 20px;">
        <p>🤖 Powered by Groq AI • 📊 Interactive Visual Analytics • 🎯 Career Optimization</p>
        <p>Note: This tool uses AI for analysis. Always review recommendations before making career decisions.</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()