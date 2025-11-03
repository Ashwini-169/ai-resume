import React from 'react';

export default function Placeholder() {
  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Page Coming Soon</h1>
        <p className="mt-2 text-gray-600">
          This feature is under development and will be available soon.
        </p>
      </div>

      <div className="card">
        <div className="card-body text-center py-12">
          <div className="text-gray-400 mb-4">
            <svg className="w-16 h-16 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">Feature Under Development</h3>
          <p className="text-gray-600">
            This page is currently being built and will be available in a future update.
          </p>
        </div>
      </div>
    </div>
  );
}
