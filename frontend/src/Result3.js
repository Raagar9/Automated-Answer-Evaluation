import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

const Result3 = () => {
    const [images, setImages] = useState([]);
    const [predictions, setPredictions] = useState([]);
    const [currentIndex, setCurrentIndex] = useState(0);
    const [loading, setLoading] = useState(true);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchImages = async () => {
            try {
                const response = await fetch('http://localhost:5000/segmented_words_cropped');
                if (!response.ok) throw new Error('Network response was not ok');
                const imageData = await response.json();
                setImages(imageData);
            } catch (error) {
                console.error('Error fetching images:', error);
            } finally {
                setLoading(false);
            }
        };

        const fetchPredictions = async () => {
            try {
                const response = await fetch('http://localhost:5000/indipredictions');
                if (!response.ok) throw new Error('Network response was not ok');
                const predictionData = await response.json();
                const formattedPredictions = predictionData.map(pred => pred.replace(/["\[\]]/g, ''));
                setPredictions(formattedPredictions);
            } catch (error) {
                console.error('Error fetching predictions:', error);
            }
        };

        fetchImages();
        fetchPredictions();
    }, []);

    const handleNext = () => {
        setCurrentIndex((prevIndex) => Math.min(prevIndex + 1, Math.min(images.length, predictions.length) - 1));
    };

    const handlePrevious = () => {
        setCurrentIndex((prevIndex) => Math.max(prevIndex - 1, 0));
    };

    if (loading) return <h2 className="text-center">Loading images and predictions...</h2>;
    if (images.length === 0 || predictions.length === 0) return <h2 className="text-center">No images or predictions available</h2>;

    return (
        <div className="container mt-5">
            <h1 className="text-center mb-4">Images and Predictions</h1>
            <div className="row justify-content-center mb-4">
                <div className="col-md-5">
                    <img
                        src={`http://localhost:5000/segmented_words_cropped/${images[currentIndex]}`}
                        alt={`Cropped Word ${currentIndex + 1}`}
                        className="img-fluid rounded shadow" // Bootstrap classes
                    />
                </div>
                <div className="col-md-5 text-center">
                    <h2>Prediction:</h2>
                    <p className="border border-primary rounded p-3 bg-light">{predictions[currentIndex]}</p>
                </div>
            </div>
            <div className="d-flex justify-content-center mb-4">
                <button className="btn btn-secondary me-2" onClick={handlePrevious} disabled={currentIndex === 0}>
                    Previous
                </button>
                <button className="btn btn-secondary" onClick={handleNext} disabled={currentIndex === Math.min(images.length, predictions.length) - 1}>
                    Next
                </button>
            </div>
            <div className="d-flex justify-content-center">
                <button className="btn btn-primary me-2" onClick={() => navigate('/result4')}>
                    Go to Result 4
                </button>
                <button className="btn btn-secondary" onClick={() => navigate('/result2')}>
                    Go Back to Result 2
                </button>
            </div>
        </div>
    );
};

export default Result3;
