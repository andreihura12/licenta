import React, {useState} from "react";
import axios from 'axios';
import './Auth.css';

const Auth = ({setToken, darkMode, toggleTheme})=>{
    const [view, setView]=useState('landing');
    const [formData, setFormData]=useState({username:'', email:'', password:''});

    const handleSubmit=async(e)=>{
        e.preventDefault();
        const isLoginAction=view==='login';
        const url= isLoginAction? 'http://127.0.0.1:8001/auth/login': 'http://127.0.0.1:8001/auth/register';

        const dataToSend=isLogin
            ?{username: formData.username, password: formData.password}
            :formData;

        try{
            const response =await axios.post(url, dataToSend);
            if(isLoginAction){
                const token=response.data.access_token;
                localStorage.setItem('token', token);
                setToken(token);
            }else{
                alert("Account created. You can now log in.");
                setView('login');
            }   
        }catch(error){
            alert(error.response?.data?.detail || "Something gone wrong.");  
        }
    };
    return(
        <div className={`app-container${darkMode?'dark-theme':''}`}>
            <header className="welcome-header">
                <h1></h1>
            </header>
        </div>
    );
};