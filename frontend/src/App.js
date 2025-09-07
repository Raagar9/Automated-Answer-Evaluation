import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Submit from './Submit';
import Result1 from './Result1';
import Result2 from './Result2'; // Import Result2
import Result3 from './Result3'; // Import Result3
import Result4 from './Result4';
import Result5 from './Result5';
import './App.css';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Submit />} />
        <Route path="/result1" element={<Result1 />} />
        <Route path="/result2" element={<Result2 />} /> {/* Add route for Result2 */}
        <Route path="/result3" element={<Result3 />} /> {/* Add route for Result3 */}
        <Route path="/result4" element={<Result4 />} /> {/* Add route for Result4 */}
        <Route path="/result5" element={<Result5 />} /> {/* Add route for Result4 */}
      </Routes>
    </Router>
  );
}

export default App;
