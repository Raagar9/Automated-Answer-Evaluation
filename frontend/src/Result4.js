import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

const Result4 = () => {
    const [predictions, setPredictions] = useState([]);
    const [correctedPredictions, setCorrectedPredictions] = useState([]);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchPredictions = async () => {
            try {
                const response = await fetch('http://localhost:5000/predictions');
                if (!response.ok) throw new Error('Network response was not ok');
                const data = await response.json();
                setPredictions(data);
            } catch (error) {
                console.error('Error fetching predictions:', error);
            }
        };

        const fetchCorrectedPredictions = async () => {
            try {
                const response = await fetch('http://localhost:5000/corrected_predictions');
                if (!response.ok) throw new Error('Network response was not ok');
                const data = await response.json();
                setCorrectedPredictions(data);
            } catch (error) {
                console.error('Error fetching corrected predictions:', error);
            }
        };

        fetchPredictions();
        fetchCorrectedPredictions();
    }, []);

    return (
        <div className="container mt-5">
            <h1 className="text-center mb-4">Direct Predictions and After Noisy Channel</h1>
            <div className="row justify-content-between mb-4">
                <div className="col-md-5">
                    <h2 className="text-center">Direct Predictions</h2>
                    <pre className="border border-secondary rounded p-3 bg-light">
                        {predictions.map((prediction, index) => (
                            <span key={index}>{prediction}<br /></span>
                        ))}
                    </pre>
                </div>
                <div className="col-md-5">
                    <h2 className="text-center">After Noisy Channel</h2>
                    <pre className="border border-success rounded p-3 bg-light">
                        {correctedPredictions.map((correctedPrediction, index) => (
                            <span key={index}>{correctedPrediction}<br /></span>
                        ))}
                    </pre>
                </div>
            </div>
            <div className="d-flex justify-content-center">
                <button className="btn btn-primary me-2" onClick={() => navigate('/result5')}>
                    Go to Result 5
                </button>
                <button className="btn btn-secondary" onClick={() => navigate('/result3')}>
                    Go Back to Result 3
                </button>
            </div>
        </div>
    );
};

export default Result4;
