import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import './App.css';

function Submit() {
  const [referenceAnswer, setReferenceAnswer] = useState('');
  const [userAnswerFile, setUserAnswerFile] = useState(null);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!userAnswerFile) {
      alert('Please upload an answer image.');
      return;
    }

    const formData = new FormData();
    formData.append('reference_answer', referenceAnswer);
    formData.append('user_answer', userAnswerFile);

    try {
      await axios.post('http://localhost:5000/submit', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      navigate('/result1');  // Navigate to the result page on success
    } catch (error) {
      console.error('Error submitting data:', error);
      alert('There was an issue with your submission.');
    }
  };

  return (
    <div className="container mt-5">
      <h1 className="text-center mb-4">Answer Submission</h1>
      <form onSubmit={handleSubmit} className="border p-4 rounded shadow">
        <div className="mb-3">
          <label className="form-label">Reference Answer:</label>
          <textarea
            value={referenceAnswer}
            onChange={(e) => setReferenceAnswer(e.target.value)}
            rows="4"
            className="form-control"
            required
          />
        </div>
        <div className="mb-3">
          <label className="form-label">Upload Answer Image (PNG):</label>
          <input
            type="file"
            accept="image/png"
            onChange={(e) => setUserAnswerFile(e.target.files[0])}
            className="form-control"
            required
          />
        </div>
        <button type="submit" className="btn btn-primary w-100">Submit</button>
      </form>
    </div>
  );
}

export default Submit;
