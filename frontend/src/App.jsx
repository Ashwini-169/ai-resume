import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from './stores/authStore';

// Layout Components
import Layout from './components/Layout';
import PublicLayout from './components/PublicLayout';

// Page Components
import Dashboard from './pages/Dashboard';
import ResumeBuilder from './pages/ResumeBuilder';
import MasterResume from './pages/MasterResume';
import JobDescriptionInput from './pages/JobDescriptionInput';
import SkillGapAnalysis from './pages/SkillGapAnalysis';
import ComparisonView from './pages/ComparisonView';
import ATSScore from './pages/ATSScore';
import LearningPath from './pages/LearningPath';
import Courses from './pages/Courses';
import Profile from './pages/Profile';
import Login from './pages/Login';
import Register from './pages/Register';
import NotFound from './pages/NotFound';

// Loading Component
import LoadingScreen from './components/LoadingScreen';

function App() {
  const { isAuthenticated, isLoading, user } = useAuthStore();

  // Show loading screen while checking authentication
  if (isLoading) {
    return <LoadingScreen />;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Routes>
        {/* Public Routes */}
        <Route path="/auth" element={<PublicLayout />}>
          <Route path="login" element={<Login />} />
          <Route path="register" element={<Register />} />
        </Route>

        {/* Protected Routes */}
        <Route
          path="/"
          element={isAuthenticated ? <Layout /> : <Navigate to="/auth/login" replace />}
        >
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="resume" element={<ResumeBuilder />} />
          <Route path="resume/master" element={<MasterResume />} />
          <Route path="job-description" element={<JobDescriptionInput />} />
          <Route path="skill-gap" element={<SkillGapAnalysis />} />
          <Route path="comparison" element={<ComparisonView />} />
          <Route path="ats-score" element={<ATSScore />} />
          <Route path="learning" element={<LearningPath />} />
          <Route path="courses" element={<Courses />} />
          <Route path="profile" element={<Profile />} />
        </Route>

        {/* Catch all route */}
        <Route path="*" element={<NotFound />} />
      </Routes>
    </div>
  );
}

export default App;