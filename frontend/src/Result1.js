import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

const Result1 = () => {
    const [images, setImages] = useState([]);
    const [currentIndex, setCurrentIndex] = useState(0);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchImages = async () => {
            try {
                const response = await fetch('http://localhost:5000/images');
                const imageData = await response.json();
                setImages(imageData);
            } catch (error) {
                console.error('Error fetching images:', error);
            }
        };
        fetchImages();
    }, []);

    const handleNext = () => {
        setCurrentIndex((prevIndex) => Math.min(prevIndex + 1, images.length - 1));
    };

    const handlePrevious = () => {
        setCurrentIndex((prevIndex) => Math.max(prevIndex - 1, 0));
    };

    const handleGoToResult2 = () => {
        navigate('/result2');
    };

    return (
        <div className="container mt-5">
            <h1 className="text-center mb-4">Segmented Lines</h1>
            {images.length > 0 && (
                <div className="text-center mb-4">
                    <img
                        src={`http://localhost:5000/images/${images[currentIndex]}`}
                        alt={`Segmented Line ${currentIndex + 1}`}
                        className="img-fluid border rounded shadow"
                        style={{ width: '80%', height: 'auto' }}
                    />
                    <div className="mt-3">
                        <button 
                            className="btn btn-secondary me-2" 
                            onClick={handlePrevious} 
                            disabled={currentIndex === 0}
                        >
                            Previous
                        </button>
                        <button 
                            className="btn btn-secondary" 
                            onClick={handleNext} 
                            disabled={currentIndex === images.length - 1}
                        >
                            Next
                        </button>
                    </div>
                </div>
            )}
            <div className="text-center">
                <button className="btn btn-primary me-2" onClick={() => navigate('/result2')}>
                    Go to Result 2
                </button>
                <button className="btn btn-secondary" onClick={() => navigate('/')}>
                    Go Back to Home
                </button>
            </div>
        </div>
    );
};

export default Result1;
