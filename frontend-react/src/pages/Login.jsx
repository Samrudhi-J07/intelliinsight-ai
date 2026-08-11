import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

export default function Login() {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    const url = isLogin ? 'https://intelliinsight-api.onrender.com/api/auth/token' : 'https://intelliinsight-api.onrender.com/api/auth/register';
    
    try {
      let body;
      let headers = {};
      
      if (isLogin) {
        // OAuth2 Password Request Form needs URL encoded data
        body = new URLSearchParams();
        body.append('username', email);
        body.append('password', password);
        headers['Content-Type'] = 'application/x-www-form-urlencoded';
      } else {
        body = JSON.stringify({ email, password, full_name: fullName });
        headers['Content-Type'] = 'application/json';
      }

      const res = await fetch(url, {
        method: 'POST',
        headers,
        body
      });

      const data = await res.json();
      
      if (!res.ok) throw new Error(data.detail || 'Authentication failed');

      if (isLogin) {
        localStorage.setItem('token', data.access_token);
        navigate('/');
      } else {
        setIsLogin(true);
        setError('Registration successful! Please log in.');
      }
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#0f172a] text-white">
      <div className="bg-gray-800 p-8 rounded-xl shadow-2xl w-96 border border-gray-700">
        <h2 className="text-3xl font-bold mb-6 text-center text-blue-400">
          {isLogin ? 'Welcome Back' : 'Create Account'}
        </h2>
        
        {error && <div className="bg-red-900/50 text-red-300 p-3 rounded mb-4 text-sm border border-red-500">{error}</div>}

        <form onSubmit={handleSubmit} className="space-y-4">
          {!isLogin && (
            <div>
              <label className="block text-sm text-gray-400 mb-1">Full Name</label>
              <input 
                type="text" required
                className="w-full bg-gray-900 border border-gray-700 rounded p-2 focus:border-blue-500 focus:outline-none"
                value={fullName} onChange={e => setFullName(e.target.value)}
              />
            </div>
          )}
          <div>
            <label className="block text-sm text-gray-400 mb-1">Email</label>
            <input 
              type="email" required
              className="w-full bg-gray-900 border border-gray-700 rounded p-2 focus:border-blue-500 focus:outline-none"
              value={email} onChange={e => setEmail(e.target.value)}
            />
          </div>
          <div>
            <label className="block text-sm text-gray-400 mb-1">Password</label>
            <input 
              type="password" required
              className="w-full bg-gray-900 border border-gray-700 rounded p-2 focus:border-blue-500 focus:outline-none"
              value={password} onChange={e => setPassword(e.target.value)}
            />
          </div>

          <button type="submit" className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded transition-colors mt-6">
            {isLogin ? 'Sign In' : 'Register'}
          </button>
        </form>

        <p className="mt-4 text-center text-sm text-gray-400">
          {isLogin ? "Don't have an account? " : "Already have an account? "}
          <button onClick={() => setIsLogin(!isLogin)} className="text-blue-400 hover:underline">
            {isLogin ? 'Sign up' : 'Log in'}
          </button>
        </p>
      </div>
    </div>
  );
}
