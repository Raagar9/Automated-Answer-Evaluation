import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

const Result2 = () => {
    const [uncroppedImages, setUncroppedImages] = useState([]);
    const [croppedImages, setCroppedImages] = useState([]);
    const [currentIndex, setCurrentIndex] = useState(0);
    const [loading, setLoading] = useState(true);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchImages = async () => {
            try {
                const uncroppedResponse = await fetch('http://localhost:5000/segmented_words_uncropped');
                const uncroppedData = await uncroppedResponse.json();
                setUncroppedImages(uncroppedData);

                const croppedResponse = await fetch('http://localhost:5000/segmented_words_cropped');
                const croppedData = await croppedResponse.json();
                setCroppedImages(croppedData);
            } catch (error) {
                console.error('Error fetching images:', error);
            } finally {
                setLoading(false);
            }
        };

        fetchImages();
    }, []);

    const handleNext = () => {
        setCurrentIndex((prevIndex) => Math.min(prevIndex + 1, uncroppedImages.length - 1));
    };

    const handlePrevious = () => {
        setCurrentIndex((prevIndex) => Math.max(prevIndex - 1, 0));
    };

    // Render loading state or images
    if (loading) {
        return <h2 className="text-center">Loading images...</h2>;
    }

    if (uncroppedImages.length === 0 && croppedImages.length === 0) {
        return <h2 className="text-center">No images available</h2>;
    }

    return (
        <div className="container mt-5">
            <h1 className="text-center mb-4">Segmented Words</h1>
            {uncroppedImages.length > 0 && croppedImages.length > 0 && (
                <div className="row mb-4">
                    <div className="col text-center">
                        <img
                            src={`http://localhost:5000/segmented_words_uncropped/${uncroppedImages[currentIndex]}`}
                            alt={`Uncropped Word ${currentIndex + 1}`}
                            className="img-fluid border rounded shadow"
                        />
                    </div>
                    <div className="col text-center">
                        <img
                            src={`http://localhost:5000/segmented_words_cropped/${croppedImages[currentIndex]}`}
                            alt={`Cropped Word ${currentIndex + 1}`}
                            className="img-fluid border rounded shadow"
                        />
                    </div>
                </div>
            )}
            <div className="text-center mb-4">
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
                    disabled={currentIndex === uncroppedImages.length - 1}
                >
                    Next
                </button>
            </div>
            <div className="text-center">
                <button className="btn btn-primary me-2" onClick={() => navigate('/result3')}>
                    Go to Result 3
                </button>
                <button className="btn btn-secondary" onClick={() => navigate('/result1')}>
                    Go Back to Result 1
                </button>
            </div>
        </div>
    );
};

export default Result2;
