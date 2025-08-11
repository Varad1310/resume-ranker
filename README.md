     # ATS Resume Ranker

     A web application to rank resumes based on a job description using ATS scoring (skills, experience, education, projects) and BERT-based semantic similarity.

     ## Setup

     ### Backend
     ```bash
     cd backend
     python3 -m venv venv
     source venv/bin/activate
     pip install -r requirements.txt
     python app.py
     ```

     ### Frontend
     ```bash
     cd frontend/my-app
     npm install
     npm start
     ```

     ### Dependencies
     - Python 3.9
     - Node.js
     - See `backend/requirements.txt` and `frontend/my-app/package.json`

     ## Usage
     - Access `http://localhost:3000`.
     - Enter a job description and upload PDF/DOCX resumes.
     - View ranked results with ATS Score, Semantic Similarity, and Final Score.

     ## Features
     - Parses PDF/DOCX resumes using `PyPDF2` and `python-docx`.
     - Computes ATS scores: skills (40%), experience (30%), education (20%), projects (10%).
     - Uses `sentence-transformers` (`all-MiniLM-L6-v2`) for semantic similarity.
     - Final score: 60% ATS + 40% semantic.
     - Professional UI with Tailwind CSS (broader job description container).
     ```
