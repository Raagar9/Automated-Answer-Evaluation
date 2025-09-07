import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

const Result5 = () => {
    const [evaluationScores, setEvaluationScores] = useState([]);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchEvaluationScores = async () => {
            try {
                const response = await fetch('http://localhost:5000/evaluation_scores');
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                const data = await response.json();
                setEvaluationScores(data);
            } catch (error) {
                console.error('Error fetching evaluation scores:', error);
            }
        };

        fetchEvaluationScores();
    }, []);

    return (
        <div className="container mt-5">
            <h1 className="text-center mb-4 text-primary">Evaluation Scores</h1>
            <pre className="border border-secondary rounded p-3 bg-white shadow" style={{ whiteSpace: 'pre-wrap', wordWrap: 'break-word', fontSize: '1.2rem' }}>
                {evaluationScores.map((score, index) => (
                    <span key={index}>{score}<br /></span>
                ))}
            </pre>
            <div className="text-center mt-4">
                <button 
                    className="btn btn-secondary"
                    onClick={() => navigate('/result4')}
                >
                    Go Back to Result 4
                </button>
            </div>
        </div>
    );
};

export default Result5;
