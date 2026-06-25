import React, { useState } from "react";
import axios from 'axios';
import './Auth.css';

const Auth = ({ setToken, darkMode, toggleTheme }) => {
  const [view, setView] = useState('landing');
  const [formData, setFormData] = useState({ username: '', email: '', password: ''});
  const [showPassword, setShowPassword]=useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const isLoginAction = view === 'login';
    const url = isLoginAction ? 'http://127.0.0.1:8001/auth/login' : 'http://127.0.0.1:8001/auth/register';

    const dataToSend = isLoginAction
      ? { username: formData.username, password: formData.password }
      : formData;

    try {
      const response = await axios.post(url, dataToSend);

      if (isLoginAction) {
        const token = response.data.access_token;
        localStorage.setItem('token', token);
        setToken(token);
      } else {
        alert("Account created. You can now log in.");
        setView('login');
      }
    } catch (error) {
      alert(error.response?.data?.detail || "Something went wrong.");
    }
  };

  return (
    <div className={`app-container ${darkMode ? 'dark-theme' : ''}`}>
      <header className="welcome-header">
        <h1>Welcome to car recognition</h1>
      </header>

      <main className="content-body">
        <div className="auth-card animated-fade-in">
          {view === 'landing' && (
            <div className="landing-view">
              <h2>Welcome</h2>
              <div className="auth-button-group">
                <button className="scan-button" onClick={() => setView('login')}>
                  Log in
                </button>
                <button className="scan-button-secondary" onClick={() => setView('register')}>
                  Register
                </button>
              </div>
            </div>
          )}

          {view !== 'landing' && (
            <>
              <h2 className="auth-title">{view === 'login' ? 'log in' : 'register'}</h2>
              <form className="auth-form-group" onSubmit={handleSubmit}>
                <div className="input-field">
                  <label>Username</label>
                  <input
                    className="auth-input"
                    type="text"
                    placeholder="Username"
                    value={formData.username}
                    onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                    required
                  />
                </div>

                {view === 'register' && (
                  <div className="input-field">
                    <label>Email</label>
                    <input
                      className="auth-input"
                      type="email"
                      placeholder="email@example.com"
                      value={formData.email}
                      onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                      required
                    />
                  </div>
                )}

                <div className="input-field">
                  <label>Password</label>
                  <div className="password-wrapper">
                    <input
                      className="auth-input"
                      type={showPassword? "text" : "password"}
                      placeholder={showPassword? "Password" : "********"}
                      value={formData.password}
                      onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                      required
                    />
                    <button
                      type="button"
                      className="password-toggle-btn"
                      onClick={() => setShowPassword(!showPassword)}                  
                    >
                      {showPassword ? "Hide" : "Show"}
                    </button>
                  </div>
                </div>

                <button className="scan-button" type="submit">
                  {view === 'login' ? 'Get in your account' : 'Submit register'}
                </button>
              </form>

              <button className="back-link" onClick={() => setView('landing')}>
                Back to landing page
              </button>
            </>
          )}
        </div>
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

export default Auth;