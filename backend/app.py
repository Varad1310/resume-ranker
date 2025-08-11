from flask import Flask, request, jsonify
from flask_cors import CORS
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from rake_nltk import Rake
from sentence_transformers import SentenceTransformer, util
import re
import os
import PyPDF2
import docx
import io

app = Flask(__name__)
CORS(app, resources={r"/rank": {"origins": "http://localhost:3000"}})

# NLTK setup
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)
stop_words = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

# Sentence Transformer model
try:
    model = SentenceTransformer('all-MiniLM-L6-v2')
except Exception as e:
    print(f"Error loading SentenceTransformer: {e}")
    raise

# RAKE for keyword extraction
rake = Rake()

def preprocess_text(text):
    if not text:
        return ''
    tokens = word_tokenize(text.lower())
    tokens = [lemmatizer.lemmatize(word) for word in tokens if word.isalnum() and word not in stop_words]
    return ' '.join(tokens)

def extract_pdf_text(file_content):
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
        text = ''
        for page in pdf_reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted
        return text
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return ''

def extract_docx_text(file_content):
    try:
        doc = docx.Document(io.BytesIO(file_content))
        text = ' '.join([para.text for para in doc.paragraphs if para.text])
        return text
    except Exception as e:
        print(f"Error extracting DOCX: {e}")
        return ''

def parse_job_description(job_desc):
    preprocessed = preprocess_text(job_desc)
    rake.extract_keywords_from_text(job_desc)
    job_keywords = rake.get_ranked_phrases()[:20]
    exp_match = re.search(r'(\d+)\s*(?:\+?)\s*(years?|yrs?)', job_desc.lower())
    required_exp_years = float(exp_match.group(1)) if exp_match else 0.0
    education_keywords = ['bachelor', 'master', 'phd', 'degree', 'bsc', 'msc', 'bs', 'ms']
    job_education = [kw for kw in education_keywords if kw in job_desc.lower()]
    projects_required = 'project' in job_desc.lower()
    return {
        'skills': set([kw.lower() for kw in job_keywords]),
        'required_exp_years': required_exp_years,
        'education': set(job_education),
        'projects_required': projects_required,
        'preprocessed_text': preprocessed
    }

def parse_resume(file_content, filename):
    try:
        if filename.endswith('.pdf'):
            text = extract_pdf_text(file_content)
        elif filename.endswith(('.docx', '.doc')):
            text = extract_docx_text(file_content)
        else:
            return None
        
        if not text:
            return None
        
        preprocessed = preprocess_text(text)
        text_lower = text.lower()
        
        # Extract experience
        exp_match = re.search(r'(\d+)\s*(?:years?|yrs?)', text_lower)
        resume_exp_years = float(exp_match.group(1)) if exp_match else 0.0
        
        # Extract skills (simple word overlap with job skills)
        resume_words = set(preprocessed.split())
        
        # Extract education
        education_keywords = ['bachelor', 'master', 'phd', 'degree', 'bsc', 'msc', 'bs', 'ms']
        resume_education = set([kw for kw in education_keywords if kw in text_lower])
        
        # Check for projects
        has_projects = 'project' in text_lower
        
        return {
            'skills': resume_words,
            'exp_years': resume_exp_years,
            'education': resume_education,
            'has_projects': has_projects,
            'preprocessed_text': preprocessed
        }
    except Exception as e:
        print(f"Error parsing resume {filename}: {e}")
        return None

@app.route('/rank', methods=['POST'])
def rank_resumes():
    if 'job_desc' not in request.form or not request.form['job_desc'].strip():
        return jsonify({'error': 'Job description is required'}), 400
    
    job_desc = request.form['job_desc']
    job_data = parse_job_description(job_desc)
    
    resumes = []
    resume_files = request.files.getlist('resumes')
    for file in resume_files:
        if file.filename.endswith(('.pdf', '.docx', '.doc')):
            content = file.read()
            resume_data = parse_resume(content, file.filename)
            if resume_data:
                skills_intersection = resume_data['skills'].intersection(job_data['skills'])
                skills_score = (len(skills_intersection) / len(job_data['skills']) * 100) if job_data['skills'] else 100.0
                exp_score = min(resume_data['exp_years'] / job_data['required_exp_years'] * 100, 100) if job_data['required_exp_years'] > 0 else 100.0
                edu_match = bool(resume_data['education'].intersection(job_data['education']))
                edu_score = 100.0 if edu_match else 0.0
                project_score = 100.0 if resume_data['has_projects'] and job_data['projects_required'] else (0.0 if job_data['projects_required'] else 100.0)
                ats_score = (0.4 * skills_score) + (0.3 * exp_score) + (0.2 * edu_score) + (0.1 * project_score)
                
                try:
                    job_embedding = model.encode(job_data['preprocessed_text'])
                    resume_embedding = model.encode(resume_data['preprocessed_text'])
                    sem_sim = util.cos_sim(job_embedding, resume_embedding).item() * 100
                except Exception as e:
                    print(f"Error computing semantic similarity for {file.filename}: {e}")
                    sem_sim = 0.0
                
                final_score = 0.6 * ats_score + 0.4 * sem_sim
                resumes.append({
                    'filename': file.filename,
                    'ats_score': round(ats_score, 2),
                    'semantic_similarity': round(sem_sim, 2),
                    'final_score': round(final_score, 2)
                })
    
    if not resumes:
        return jsonify({'error': 'At least one valid PDF/DOCX resume is required'}), 400
    
    ranked = sorted(resumes, key=lambda x: x['final_score'], reverse=True)
    return jsonify({'ranked_resumes': ranked})

if __name__ == '__main__':
    app.run(debug=True, port=5000)