import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [jobDesc, setJobDesc] = useState('');
  const [resumes, setResumes] = useState([]);
  const [rankedResumes, setRankedResumes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileChange = (e) => {
    setResumes(e.target.files);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!jobDesc.trim() || resumes.length === 0) {
      setError('Please provide a job description and at least one resume (PDF/DOCX).');
      return;
    }

    setLoading(true);
    setError('');
    const formData = new FormData();
    formData.append('job_desc', jobDesc);
    for (let i = 0; i < resumes.length; i++) {
      const file = resumes[i];
      if (file.name.endsWith('.pdf') || file.name.endsWith('.docx') || file.name.endsWith('.doc')) {
        formData.append('resumes', file);
      }
    }

    try {
      const response = await axios.post('http://localhost:5000/rank', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setRankedResumes(response.data.ranked_resumes);
    } catch (err) {
      setError('Error processing request: ' + (err.response?.data?.error || err.message));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App min-h-screen bg-gray-100 flex items-center justify-center p-4">
      <div className="w-full max-w-4xl bg-white shadow-lg rounded-lg p-8">
        <h1 className="text-3xl font-bold text-gray-800 mb-6 text-center">ATS Resume Screening and Ranking</h1>
        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-gray-700 font-medium mb-2" htmlFor="jobDesc">Job Description</label>
            <textarea
              id="jobDesc"
              value={jobDesc}
              onChange={(e) => setJobDesc(e.target.value)}
              className="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              rows={6}
              placeholder="Enter job description (e.g., Python developer with 5+ years experience...)"
              required
            />
          </div>
          <div>
            <label className="block text-gray-700 font-medium mb-2" htmlFor="resumes">Upload Resumes (PDF/DOCX)</label>
            <input
              id="resumes"
              type="file"
              multiple
              accept=".pdf,.docx,.doc"
              onChange={handleFileChange}
              className="w-full p-3 border border-gray-300 rounded-lg file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-blue-500 file:text-white file:hover:bg-blue-600"
              required
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className={`w-full py-3 rounded-lg text-white font-medium ${loading ? 'bg-gray-400 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700'}`}
          >
            {loading ? 'Processing...' : 'Rank Resumes'}
          </button>
        </form>
        {error && <p className="error text-red-500 mt-4 text-center">{error}</p>}
        {rankedResumes.length > 0 && (
          <div className="mt-8">
            <h2 className="text-2xl font-semibold text-gray-800 mb-4">Ranked Resumes (Highest Score First)</h2>
            <div className="overflow-x-auto">
              <table className="w-full table-auto border-collapse bg-white shadow-sm rounded-lg">
                <thead>
                  <tr className="bg-gray-200 text-gray-700">
                    <th className="py-3 px-4 border-b">Rank</th>
                    <th className="py-3 px-4 border-b">Filename</th>
                    <th className="py-3 px-4 border-b">ATS Score (%)</th>
                    <th className="py-3 px-4 border-b">Semantic Similarity (%)</th>
                    <th className="py-3 px-4 border-b">Final Score (%)</th>
                  </tr>
                </thead>
                <tbody>
                  {rankedResumes.map((resume, index) => (
                    <tr key={index} className="hover:bg-gray-50">
                      <td className="py-3 px-4 border-b text-center">{index + 1}</td>
                      <td className="py-3 px-4 border-b">{resume.filename}</td>
                      <td className="py-3 px-4 border-b text-center">{resume.ats_score}</td>
                      <td className="py-3 px-4 border-b text-center">{resume.semantic_similarity}</td>
                      <td className="py-3 px-4 border-b text-center font-medium">{resume.final_score}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;