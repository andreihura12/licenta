import logo from './logo.svg';
import './App.css';
import Auth from './Auth'
import React, {useState, useRef, useEffect} from 'react';
import { jwtDecode } from 'jwt-decode';
import axios from 'axios';

const PredictionItem=({pred,index})=>{
  const [showPhotos, setShowPhotos] = useState(false);

  return(
    <li className={`prediction-item ${index===0? 'top-match': ''}`}>
      <div className="prediction-header-container">
        <div className={`prediction-header ${index===0? 'bold': ''}`}>
          <span>{index+1}. {pred.car_model}</span>
          <span>{(pred.confidence*100).toFixed(2)}%</span>
        </div>
        <div className="prediction-actions-wrapper">
          {pred.similar_images && pred.similar_images.length>0 && (
            <button
            className="toggle-photos-btn"
            onClick={()=>setShowPhotos(!showPhotos)}
            >
              {showPhotos ? "Hide similar photos": "Show similar photos"}
            </button>
          )}

          {pred.euro_class&&(
            <div className="euro-badges-container">
              {pred.euro_class.split(/,\s*/).map((norma,idx)=>(
                <span key={idx} className="euro-badge-textbox">
                  {norma}
                </span>
              ))}
            </div>
          )}
        </div>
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

const MainApp=({token, username, handleLogout, darkMode, toggleTheme})=> {
  const [view, setView]=useState('scan'); 
  const [file, setFile]=useState(null);
  const [preview, setPreview]=useState(null);
  const [result, setResult]=useState(null)
  const [loading, setLoading]=useState(false);
  const [history, setHistory]=useState([]); 
  const [errorMsg, setErrorMsg]=useState(null);
  const fileInputRef=useRef(null);


  const fetchHistory = async () => {
    try {
      const response = await axios.get('http://127.0.0.1:8002/predict/history', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
  
      const sortedHistory = response.data.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
      setHistory(sortedHistory);
      setView('history'); 
    } catch (error) {
      console.error("Error fetching history: ", error);
      alert("Could not retrieve history from server.");
    }
  };

  const handleUpload = async () => {
    if(!file) return alert("No image input");

    const formData=new FormData();
    formData.append('file', file);

    setLoading(true);
    setErrorMsg(null);
    try{
      const response=await axios.post('http://127.0.0.1:8002/predict/', formData,{
       headers:{
        'Content-Type':'multipart/form-data',
        'Authorization':`Bearer ${token}`
       }
      });
      setResult(response.data);
    } catch (error){
      console.error("Upload error: ", error);
      setResult(null);

      if(error.response?.status===401){
        alert("Unauthorised or expired session. Please sign in again.");
        handleLogout();
      }else if(error.response?.status===400){
        setErrorMsg(error.response.data.detail || "No car found! Please try again.");
      }else{
        alert("Something is wrong with the server");
      }
    }
    setLoading(false);
  };

  const handleFileChange = (e)=>{
    const selectedFile=e.target.files[0];
    if(selectedFile){
      setFile(selectedFile);
      setPreview(URL.createObjectURL(selectedFile));
      setResult(null);
      setErrorMsg(null);
    }
  };

  const clearFile=()=>{
    setFile(null);
    setPreview(null);
    setResult(null);
    setErrorMsg(null);
    if (fileInputRef.current){
      fileInputRef.current.value="";
    }
  };

 return(
   <div className={`app-container ${darkMode? 'dark-theme': ''}`}>
    <header className= "welcome-header">
     <div className="header-left">
      {username && (
        <div className="user-nav-container">
          <span className="welcome-user-text">Welcome, <strong className="user-highlight">{username}</strong>!</span>
          {view === 'scan' ? (
            <button className="history-toggle-btn" onClick={fetchHistory}>
              View History
            </button>
          ) : (
            <button className="history-toggle-btn back-btn" onClick={() => setView('scan')}>
              Back to Scan
            </button>
          )}
        </div>
      )}
     </div>

     <h1>{view === 'scan' ? 'Main page' : 'History'}</h1>

     <div className="header-controls">
      <button className="logout-btn" onClick={handleLogout}>
        Disconnect
      </button>
     </div>
    </header>
    
    <main className="content-body">
      {view === 'scan' ? (
        
        <div className="animated-fade-in">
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
              
               {result.warning &&(
                <p className="low-confidence-text">
                  {result.warning}
                </p>
               )}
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
          {errorMsg && (
            <div className="results-card error-card">
              <div className="error-container">
                <span className="error-icon"></span>
                <h3 className="error-title">Validation Alert</h3>
                <p className="error-text">
                  {errorMsg}
                </p>
              </div>
            </div>
          )}
        </div>
      ) : (
      

        <div className="history-section animated-fade-in">
          {history.length === 0 ? (
            <div className="results-card" >
              <p>No scans found in your history.</p>
            </div>
          ) : (
            history.map((entry) => (
              <div key={entry.id} className="results-card" >
                <h3>
                  Scan Date: <span className="filename-highlight">
                    {new Date(entry.timestamp + 'Z').toLocaleString('ro-RO')}
                  </span>
                </h3>
                <hr />

                {entry.image_url && (
                  <div className="history-image-container">
                    <img 
                      src={entry.image_url} 
                      alt="Scanned car preview" 
                      className="history-preview-img" 
                    />
                  </div>
                )}
                
                {entry.warning && (
                  <p className="low-confidence-text">
                    {entry.warning}
                  </p>
                )}
                
                <ul className="prediction-list">
                  {entry.top_predictions.map((pred, index) => (
                    <PredictionItem
                      key={index}
                      pred={pred}
                      index={index}
                    />
                  ))}
                </ul>
              </div>
            ))
          )}
        </div>
      )}
    </main>
    <footer className="welcome-footer">
      <div className="footer-right">
        <button className="theme-toggle-btn" onClick={toggleTheme}>
        {darkMode ? 'Dark Mode: ON': 'Dark Mode: OFF'}
        </button>
      </div>
    </footer>
   </div>
 );
};

function App(){
  const [token, setToken]=useState(localStorage.getItem('token'));
  const [darkMode, setDarkMode]=useState(false);
  const [username, setUsername]= useState('');

  useEffect(() => {
    const storedToken=localStorage.getItem('token');

    if(storedToken){
      try{
        const decodedToken=jwtDecode(storedToken);
        const currentTime=Date.now()/1000;

        if(decodedToken.exp<currentTime){
          handleLogout();
        }else{
          setUsername(decodedToken.username || "Utilizator");
        }
      }catch(error){
        console.error("Cannot validate token: ",error);
        localStorage.removeItem('token');
        setToken(null);
      }
    }
  }, [token]);

  const toggleTheme=()=>{
    setDarkMode(!darkMode);
  };

  const handleLogout=()=>{
    localStorage.removeItem('token');
    setToken(null);
    setUsername('');
  };

  return(
    <>
      {!token ? (
        <Auth setToken={setToken} darkMode={darkMode} toggleTheme={toggleTheme}/>
      ) :(
        <MainApp token={token} username={username} handleLogout={handleLogout} darkMode={darkMode} toggleTheme={toggleTheme}/>
      )}
    </>
  );
}

export default App;