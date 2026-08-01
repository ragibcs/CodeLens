import React from 'react';

export const App: React.FC = () => {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-900 text-gray-100 p-4">
      <div className="max-w-md w-full bg-gray-800 border border-gray-700 rounded-lg p-6 text-center shadow-xl">
        <h1 className="text-2xl font-bold mb-2 text-indigo-400">AI Code Review Platform</h1>
        <p className="text-gray-400 text-sm mb-4">CodeLens Monorepo Scaffold Baseline</p>
        <div className="inline-block px-3 py-1 bg-indigo-950 text-indigo-300 text-xs font-semibold rounded-full border border-indigo-800">
          Phase 4 Ready — Clean Architecture
        </div>
      </div>
    </div>
  );
};

export default App;
