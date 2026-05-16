import logo from './logo.svg';
import './App.css';
import React, {useState, useRef} from 'react';
import axios from 'axios';

const PredictionItem=({pred,index})=>{
  const [showPhotos, setShowPhotos] = useState(false);

  return(
    <li className={`prediction-item ${index===0? 'top-match': ''}`}>
      <div class-name="prediction-header-container">
        <div className={`prediction-header ${index===0? 'bold': ''}`}>
          <span>{index+1}. {pred.car_model}</span>
          <span>{(pred.confidence*100).toFixed(2)}%</span>
        </div>

        {pred.similar_images && pred.similar_images.length>0 && (
          <button
           className="toggle-photos-btn"
           onClick={()=>setShowPhotos(!showPhotos)}
          >
            {showPhotos ? "Hide similar photos": "Show similar photos"}
          </button>
        )}
      </div>

      {showPhotos && pred.similar_images &&(
        <div className="similar-images-container">
          {pred.similar_images.map((img,i)=>(
            <img
             key={i}
             src={img}
             alt="similar"
             className="similar-img"
             onClick={()=>window.open(img, '_blank')}
            />
          ))}
        </div>
      )}
    </li>
  );
};

function App() {
  const [file, setFile]=useState(null);
  const [preview, setPreview]=useState(null);
  const [result, setResult]=useState(null)
  const [loading, setLoading]=useState(false);
  const [darkMode, setDarkMode]=useState(true);
  const fileInputRef=useRef(null);

  const handleUpload = async () =>{
    if(!file) return alert("No image input");

    const formData=new FormData();
    formData.append('file', file);

    setLoading(true);
    try{
      const response=await axios.post('http://127.0.0.1:8002/predict/', formData );
      setResult(response.data);
    } catch (error){
      console.error("Upload error: ", error);
      alert("Somthing is wrong with the server.");
    }
    setLoading(false);
  };

  const handleFileChange = (e)=>{
    const selectedFile=e.target.files[0];
    if(selectedFile){
      setFile(selectedFile);
      setPreview(URL.createObjectURL(selectedFile));
      setResult(null);
    }
  };

  const clearFile=()=>{
    setFile(null);
    setPreview(null);
    setResult(null);
    if (fileInputRef.current){
      fileInputRef.current.value="";
    }
  };

  const toggleTheme=()=>{
    setDarkMode(!darkMode)
  };

 return(
   <div className={`app-container ${darkMode? 'dark-theme': ''}`}>
    <header className= "welcome-header">
     <h1>Welcome to car recognition</h1>
     <button className="theme-toggle-btn" onClick={toggleTheme}>
        {darkMode ? 'Dark Mode: ON': 'Dark Mode: OFF'}
     </button>
    </header>
    <main className="content-body">
     <div className="upload-section">
       {preview && (
        <div className="image-preview-container">
          <img src={preview} alt="Selected car preview" className="input-preview-img"/>
          <button
            className="remove-image-btn"
            onClick={clearFile}
            title="Remove Image"
          >
            &times;
          </button>
        </div>
       )}
       {!preview && (
        <input
         ref={fileInputRef}
         className="file-input"
         type="file"
         accept="image/*"
         onChange={handleFileChange}
        />
       )}

       <br /><br />

       <button
         onClick={handleUpload}
         disabled={loading}
         className="scan-button"
       >
         {loading ? "Processing..." : "Scan car"}
       </button>
     </div>

     {result && (
       <div className="results-card">
         <h3>Results for <span className="filename-highlight">{result.filename}</span></h3>
         <hr />

         <ul className="prediction-list">
          {result.top_predictions.map((pred,index)=>(
            <PredictionItem
             key={index}
             pred={pred}
             index={index}
             />
          ))}
         </ul>
        </div>
     )}
   </main>
  </div>
 );
}

export default App;
