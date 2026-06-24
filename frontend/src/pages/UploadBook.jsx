import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';

const UploadBook = () => {
  const [title, setTitle] = useState('');
  const [author, setAuthor] = useState('');
  const [description, setDescription] = useState('');
  const [pdfFile, setPdfFile] = useState(null);
  const [coverImage, setCoverImage] = useState(null);
  const [totalPages, setTotalPages] = useState(1);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  
  const pdfInputRef = useRef(null);
  const coverInputRef = useRef(null);
  const navigate = useNavigate();

  const handlePdfChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) {
        setError('Only PDF files are allowed.');
        setPdfFile(null);
        return;
      }
      setPdfFile(file);
      setError('');
      // Pre-fill title from filename if empty
      if (!title) {
        const cleanName = file.name.replace(/\.[^/.]+$/, "").replace(/[_-]/g, " ");
        setTitle(cleanName);
      }
    }
  };

  const handleCoverChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (!file.type.startsWith('image/')) {
        setError('Cover file must be an image.');
        setCoverImage(null);
        return;
      }
      setCoverImage(file);
      setError('');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title || !author || !pdfFile) {
      setError('Title, Author, and PDF file are required.');
      return;
    }
    setError('');
    setLoading(true);

    const formData = new FormData();
    formData.append('title', title);
    formData.append('author', author);
    formData.append('description', description);
    formData.append('pdf_file', pdfFile);
    formData.append('total_pages', totalPages);
    if (coverImage) {
      formData.append('cover', coverImage);
    }

    try {
      await api.post('/api/books/', formData);
      navigate('/');
    } catch (err) {
      console.error('Error uploading book:', err);
      let errorMsg = 'Failed to upload book. Please try again.';
      if (err.response?.data) {
        const data = err.response.data;
        if (typeof data === 'object') {
          const firstKey = Object.keys(data)[0];
          const firstVal = data[firstKey];
          errorMsg = Array.isArray(firstVal) ? `${firstKey}: ${firstVal[0]}` : `${firstKey}: ${firstVal}`;
        }
      }
      setError(errorMsg);
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-4xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-8">
        <h2 className="text-3xl font-extrabold leading-7 text-gray-900 font-outfit tracking-tight">
          Upload PDF Document
        </h2>
        <p className="mt-2 text-sm text-gray-500 font-medium">
          Add new material to your library catalog
        </p>
      </div>

      {error && (
        <div className="mb-6 rounded-lg bg-red-50 border border-red-100 p-4 text-sm font-medium text-red-700">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {/* File drop and inputs */}
        <div className="md:col-span-2 space-y-6">
          <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-xs">
            <h3 className="text-base font-bold text-gray-900 mb-4">Document Details</h3>
            
            <div className="space-y-4">
              <div>
                <label htmlFor="title" className="block text-sm font-semibold text-gray-700">
                  Book Title *
                </label>
                <input
                  type="text"
                  id="title"
                  required
                  disabled={loading}
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 shadow-xs focus:border-indigo-500 focus:outline-hidden focus:ring-2 focus:ring-indigo-500/20 disabled:opacity-50 transition-all"
                  placeholder="e.g. Clean Architecture"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label htmlFor="author" className="block text-sm font-semibold text-gray-700">
                    Author *
                  </label>
                  <input
                    type="text"
                    id="author"
                    required
                    disabled={loading}
                    value={author}
                    onChange={(e) => setAuthor(e.target.value)}
                    className="mt-1 block w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 shadow-xs focus:border-indigo-500 focus:outline-hidden focus:ring-2 focus:ring-indigo-500/20 disabled:opacity-50 transition-all"
                    placeholder="e.g. Robert C. Martin"
                  />
                </div>

                <div>
                  <label htmlFor="pages" className="block text-sm font-semibold text-gray-700">
                    Total Pages (Optional)
                  </label>
                  <input
                    type="number"
                    id="pages"
                    min="1"
                    disabled={loading}
                    value={totalPages}
                    onChange={(e) => setTotalPages(parseInt(e.target.value) || 1)}
                    className="mt-1 block w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 shadow-xs focus:border-indigo-500 focus:outline-hidden focus:ring-2 focus:ring-indigo-500/20 disabled:opacity-50 transition-all"
                  />
                </div>
              </div>

              <div>
                <label htmlFor="description" className="block text-sm font-semibold text-gray-700">
                  Description
                </label>
                <textarea
                  id="description"
                  rows={4}
                  disabled={loading}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 shadow-xs focus:border-indigo-500 focus:outline-hidden focus:ring-2 focus:ring-indigo-500/20 disabled:opacity-50 transition-all"
                  placeholder="Brief summary or description of the book..."
                />
              </div>
            </div>
          </div>
        </div>

        {/* File attachments */}
        <div className="space-y-6">
          {/* PDF File Picker Card */}
          <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-xs">
            <h3 className="text-base font-bold text-gray-900 mb-3">Upload PDF *</h3>
            <div
              onClick={() => !loading && pdfInputRef.current?.click()}
              className={`flex flex-col items-center justify-center border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-all ${
                pdfFile
                  ? 'border-emerald-500 bg-emerald-50/20'
                  : 'border-gray-300 hover:border-indigo-500 hover:bg-slate-50/50'
              }`}
            >
              <input
                type="file"
                ref={pdfInputRef}
                onChange={handlePdfChange}
                accept=".pdf"
                className="hidden"
                disabled={loading}
              />
              <svg className={`mx-auto h-8 w-8 ${pdfFile ? 'text-emerald-500' : 'text-gray-400'}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
              </svg>
              <p className="mt-2 text-xs font-semibold text-gray-700 max-w-full truncate px-1">
                {pdfFile ? pdfFile.name : 'Select PDF Document'}
              </p>
              <span className="mt-1 text-xxs text-gray-400">PDF files up to 50MB</span>
            </div>
          </div>

          {/* Cover image Picker Card */}
          <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-xs">
            <h3 className="text-base font-bold text-gray-900 mb-3">Book Cover</h3>
            <div
              onClick={() => !loading && coverInputRef.current?.click()}
              className={`flex flex-col items-center justify-center border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-all ${
                coverImage
                  ? 'border-indigo-500 bg-indigo-50/10'
                  : 'border-gray-300 hover:border-indigo-500 hover:bg-slate-50/50'
              }`}
            >
              <input
                type="file"
                ref={coverInputRef}
                onChange={handleCoverChange}
                accept="image/*"
                className="hidden"
                disabled={loading}
              />
              {coverImage ? (
                <div className="relative w-full aspect-[3/4] overflow-hidden rounded-md border border-gray-200">
                  <img
                    src={URL.createObjectURL(coverImage)}
                    alt="Cover preview"
                    className="h-full w-full object-cover"
                  />
                </div>
              ) : (
                <>
                  <svg className="mx-auto h-8 w-8 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                  </svg>
                  <p className="mt-2 text-xs font-semibold text-gray-700">Select Cover Image</p>
                  <span className="mt-1 text-xxs text-gray-400">PNG, JPG formats</span>
                </>
              )}
            </div>
          </div>

          {/* Form Actions */}
          <div className="flex flex-col gap-3">
            <button
              type="submit"
              disabled={loading}
              className="flex w-full justify-center rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 disabled:opacity-50 active:scale-98 transition-all"
            >
              {loading ? (
                <div className="h-5 w-5 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
              ) : (
                'Upload & Add'
              )}
            </button>
            <button
              type="button"
              disabled={loading}
              onClick={() => navigate('/')}
              className="flex w-full justify-center rounded-lg border border-gray-200 bg-white px-4 py-2.5 text-sm font-semibold text-gray-700 hover:bg-gray-50 disabled:opacity-50 active:scale-98 transition-all"
            >
              Cancel
            </button>
          </div>
        </div>
      </form>
    </div>
  );
};

export default UploadBook;
