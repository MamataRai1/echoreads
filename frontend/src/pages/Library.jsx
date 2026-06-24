import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api, { API_BASE_URL } from '../services/api';

const Library = () => {
  const [books, setBooks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [error, setError] = useState('');

  const fetchBooks = async () => {
    try {
      const response = await api.get('/api/books/');
      setBooks(response.data);
    } catch (err) {
      console.error('Error fetching books:', err);
      setError('Failed to load library. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBooks();
  }, []);

  const handleDelete = async (id, e) => {
    e.preventDefault(); // Prevent navigating if wrapped in a link
    if (!window.confirm('Are you sure you want to delete this book?')) return;

    try {
      await api.delete(`/api/books/${id}/`);
      setBooks(books.filter((book) => book.id !== id));
    } catch (err) {
      console.error('Error deleting book:', err);
      alert('Failed to delete book. Please try again.');
    }
  };

  const getMediaUrl = (url) => {
    if (!url) return null;
    if (url.startsWith('http://') || url.startsWith('https://')) {
      return url;
    }
    return `${API_BASE_URL}${url}`;
  };

  const filteredBooks = books.filter((book) => {
    const query = searchQuery.toLowerCase();
    return (
      book.title.toLowerCase().includes(query) ||
      book.author.toLowerCase().includes(query)
    );
  });

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      {/* Page Header */}
      <div className="md:flex md:items-center md:justify-between mb-8">
        <div className="min-w-0 flex-1">
          <h2 className="text-3xl font-extrabold leading-7 text-gray-900 sm:truncate sm:text-4xl font-outfit tracking-tight">
            Your Library
          </h2>
          <p className="mt-2 text-sm text-gray-500 font-medium">
            Manage your personal collection of PDF readings
          </p>
        </div>
        <div className="mt-4 flex md:mt-0 md:ml-4">
          <Link
            to="/upload"
            className="ml-3 inline-flex items-center rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-600 transition-all duration-200 active:scale-95"
          >
            Add Book
          </Link>
        </div>
      </div>

      {/* Search Input */}
      {books.length > 0 && (
        <div className="mb-8 max-w-md">
          <label htmlFor="search" className="sr-only">
            Search Books
          </label>
          <div className="relative rounded-md shadow-xs">
            <input
              type="text"
              name="search"
              id="search"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="block w-full rounded-lg border border-gray-300 bg-white px-4 py-2.5 text-sm text-gray-900 placeholder-gray-400 focus:border-indigo-500 focus:outline-hidden focus:ring-2 focus:ring-indigo-500/20 transition-all"
              placeholder="Search by title or author..."
            />
          </div>
        </div>
      )}

      {error && (
        <div className="mb-8 rounded-lg bg-red-50 border border-red-100 p-4 text-sm font-medium text-red-700">
          {error}
        </div>
      )}

      {/* Books Content */}
      {loading ? (
        <div className="flex min-h-[400px] items-center justify-center">
          <div className="flex flex-col items-center gap-2">
            <div className="h-10 w-10 animate-spin rounded-full border-4 border-indigo-600 border-t-transparent"></div>
            <p className="font-medium text-gray-500">Loading your collection...</p>
          </div>
        </div>
      ) : filteredBooks.length > 0 ? (
        <div className="grid grid-cols-2 gap-x-6 gap-y-10 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:gap-x-8">
          {filteredBooks.map((book) => (
            <div key={book.id} className="group relative flex flex-col justify-between rounded-xl bg-white border border-gray-100 p-3 shadow-xs hover:shadow-lg transition-all duration-300 hover:-translate-y-1">
              <div className="relative aspect-[3/4] w-full overflow-hidden rounded-lg bg-gray-100 group-hover:opacity-90">
                {book.cover ? (
                  <img
                    src={getMediaUrl(book.cover)}
                    alt={book.title}
                    className="h-full w-full object-cover object-center"
                  />
                ) : (
                  <div className="flex h-full w-full items-center justify-center bg-radial from-slate-100 to-slate-200">
                    <span className="text-3xl font-extrabold text-slate-400 font-outfit uppercase">
                      {book.title.charAt(0)}
                    </span>
                  </div>
                )}
                {/* Actions overlay */}
                <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center gap-2 p-2">
                  <span className="rounded-lg bg-white px-3 py-1.5 text-xs font-bold text-gray-950 shadow-md">
                    Open Reader
                  </span>
                </div>
              </div>

              <div className="mt-4 flex-1 flex flex-col justify-between">
                <div>
                  <h3 className="text-sm font-bold text-gray-900 line-clamp-2 leading-snug">
                    {book.title}
                  </h3>
                  <p className="mt-1 text-xs font-semibold text-indigo-600">
                    {book.author}
                  </p>
                </div>
                <div className="mt-3 flex items-center justify-between border-t border-gray-100 pt-3">
                  <span className="text-xxs font-medium text-gray-400 uppercase">
                    {book.total_pages} {book.total_pages === 1 ? 'page' : 'pages'}
                  </span>
                  <button
                    onClick={(e) => handleDelete(book.id, e)}
                    className="rounded-md p-1.5 text-gray-400 hover:bg-red-50 hover:text-red-600 transition-colors"
                    title="Delete book"
                  >
                    <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                      />
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-16 px-4 rounded-2xl border-2 border-dashed border-gray-200 bg-white shadow-xs">
          <svg
            className="mx-auto h-12 w-12 text-gray-400"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            aria-hidden="true"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"
            />
          </svg>
          <h3 className="mt-2 text-sm font-bold text-gray-900">No books found</h3>
          <p className="mt-1 text-sm text-gray-500">
            {searchQuery ? "Your search query didn't match any titles or authors." : "Get started by uploading your first PDF document."}
          </p>
          <div className="mt-6">
            <Link
              to={searchQuery ? "#" : "/upload"}
              onClick={() => searchQuery && setSearchQuery('')}
              className="inline-flex items-center rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-600 transition-all"
            >
              {searchQuery ? 'Clear Search' : 'Upload PDF'}
            </Link>
          </div>
        </div>
      )}
    </div>
  );
};

export default Library;
