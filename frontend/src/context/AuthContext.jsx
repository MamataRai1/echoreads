// src/context/AuthContext.jsx
import React, { createContext, useContext, useState, useEffect } from 'react';
import api from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Fetch user profile from backend
  const fetchProfile = async () => {
    try {
      const response = await api.get('/api/auth/profile/');
      setUser(response.data);
    } catch (error) {
      console.error('Failed to fetch user profile:', error);
      logout();
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) {
      fetchProfile();
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (username, password) => {
    setLoading(true);
    try {
      const response = await api.post('/api/auth/login/', { username, password });
      localStorage.setItem('access_token', response.data.access);
      localStorage.setItem('refresh_token', response.data.refresh);
      
      await fetchProfile();
      return { success: true };
    } catch (error) {
      setLoading(false);
      const message = error.response?.data?.detail || 'Invalid username or password';
      return { success: false, error: message };
    }
  };

  const register = async (username, email, password, phone_number) => {
    setLoading(true);
    try {
      const response = await api.post('/api/auth/register/', { username, email, password, phone_number });
      localStorage.setItem('access_token', response.data.access);
      localStorage.setItem('refresh_token', response.data.refresh);
      
      // Since your default user registration setup returns a success message, 
      // calling fetchProfile() right after is safer than reading response.data.user
      await fetchProfile();
      return { success: true };
    } catch (error) {
      setLoading(false);
      let errorMsg = 'Registration failed';
      if (error.response?.data) {
        const errors = error.response.data;
        if (typeof errors === 'object') {
          const firstKey = Object.keys(errors)[0];
          const firstVal = errors[firstKey];
          errorMsg = Array.isArray(firstVal) ? firstVal[0] : firstVal;
        } else {
          errorMsg = errors;
        }
      }
      return { success: false, error: errorMsg };
    }
  };

  const logout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    setUser(null);
    setLoading(false);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};