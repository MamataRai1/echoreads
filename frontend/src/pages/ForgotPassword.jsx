// src/pages/ForgotPassword.jsx
import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../services/api';

const ForgotPassword = () => {
  const [step, setStep] = useState(1); // 1 = Enter Email/Phone, 2 = Enter OTP & Password
  const [identity, setIdentity] = useState('');
  const [otp, setOtp] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleRequestOTP = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const response = await api.post('/api/auth/forgot-password/', { identity });
      setMessage(response.data.message);
      setStep(2); // Switch layout over to the OTP token verification entry screen
    } catch (err) {
      setError(err.response?.data?.error || 'No account matched that information.');
    } finally {
      setLoading(false);
    }
  };

  const handleConfirmReset = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await api.post('/api/auth/reset-password/', { identity, otp, new_password: newPassword });
      alert('Password updated successfully!');
      navigate('/login');
    } catch (err) {
      setError(err.response?.data?.error || 'Invalid or expired OTP code.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-[calc(100vh-4rem)] items-center justify-center bg-slate-50/50 px-4 py-12 sm:px-6 lg:px-8">
      <div className="w-full max-w-md space-y-8">
        <div className="text-center">
          <h1 className="text-4xl font-extrabold tracking-tight text-indigo-600 font-outfit">EchoReads</h1>
          <p className="mt-2 text-sm text-gray-500 font-medium">Account Recovery Portal</p>
        </div>

        <div className="rounded-2xl border border-gray-200 bg-white p-8 shadow-xl">
          <h2 className="text-xl font-bold text-gray-900 mb-6">
            {step === 1 ? 'Reset your password' : 'Enter validation OTP'}
          </h2>

          {error && <div className="mb-6 rounded-lg bg-red-50 p-4 text-sm font-medium text-red-700">{error}</div>}
          {message && <div className="mb-6 rounded-lg bg-emerald-50 p-4 text-sm font-medium text-emerald-700">{message}</div>}

          {step === 1 ? (
            <form className="space-y-5" onSubmit={handleRequestOTP}>
              <div>
                <label className="block text-sm font-semibold text-gray-700">Email Address, Username, or Phone</label>
                <input
                  type="text"
                  required
                  disabled={loading}
                  value={identity}
                  onChange={(e) => setIdentity(e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 outline-hidden transition-all"
                  placeholder="Enter your user identifier"
                />
              </div>
              <button type="submit" disabled={loading} className="w-full rounded-lg bg-indigo-600 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 cursor-pointer disabled:opacity-50">
                {loading ? 'Sending...' : 'Send Reset Code'}
              </button>
            </form>
          ) : (
            <form className="space-y-5" onSubmit={handleConfirmReset}>
              <div>
                <label className="block text-sm font-semibold text-gray-700">6-Character OTP Code</label>
                <input
                  type="text"
                  required
                  maxLength={6}
                  disabled={loading}
                  value={otp}
                  onChange={(e) => setOtp(e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-center font-mono tracking-widest uppercase focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 outline-hidden transition-all"
                  placeholder="A7K9X2"
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700">New Password</label>
                <input
                  type="password"
                  required
                  disabled={loading}
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 outline-hidden transition-all"
                  placeholder="••••••••"
                />
              </div>
              <button type="submit" disabled={loading} className="w-full rounded-lg bg-indigo-600 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 cursor-pointer disabled:opacity-50">
                {loading ? 'Updating...' : 'Update Password'}
              </button>
            </form>
          )}

          <div className="mt-6 text-center">
            <Link to="/login" className="text-sm font-semibold text-indigo-600 hover:text-indigo-500 transition-colors">
              Back to Login
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ForgotPassword;