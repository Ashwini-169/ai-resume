import React from 'react';
import { Link } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';
import {
  FileText,
  Upload,
  Search,
  TrendingUp,
  BookOpen,
  Star,
  ArrowRight,
  PlusCircle
} from 'lucide-react';

export default function Dashboard() {
  const { user } = useAuthStore();

  const quickActions = [
    {
      title: 'Upload Resume',
      description: 'Upload and parse your existing resume',
      icon: Upload,
      color: 'bg-blue-500',
      link: '/resume/master'
    },
    {
      title: 'Create Resume',
      description: 'Build a new resume from scratch',
      icon: FileText,
      color: 'bg-green-500',
      link: '/resume'
    },
    {
      title: 'Analyze Job',
      description: 'Analyze a job description for skill gaps',
      icon: Search,
      color: 'bg-purple-500',
      link: '/job-description'
    },
    {
      title: 'View Learning Path',
      description: 'Get personalized learning recommendations',
      icon: BookOpen,
      color: 'bg-orange-500',
      link: '/learning'
    }
  ];

  const stats = [
    {
      label: 'Master Resumes',
      value: '2',
      change: '+1 this month',
      changeType: 'positive'
    },
    {
      label: 'Tailored Resumes',
      value: '5',
      change: '+3 this week',
      changeType: 'positive'
    },
    {
      label: 'Skills Analyzed',
      value: '24',
      change: '+6 this month',
      changeType: 'positive'
    },
    {
      label: 'ATS Score Improvement',
      value: '+18%',
      change: 'Average increase',
      changeType: 'positive'
    }
  ];

  const recentActivity = [
    {
      type: 'resume_upload',
      title: 'Uploaded Senior Developer Resume',
      time: '2 hours ago',
      icon: Upload
    },
    {
      type: 'job_analysis',
      title: 'Analyzed Frontend Developer position at TechCorp',
      time: '1 day ago',
      icon: Search
    },
    {
      type: 'resume_tailored',
      title: 'Created tailored resume for Data Scientist role',
      time: '3 days ago',
      icon: FileText
    },
    {
      type: 'skill_gap',
      title: 'Completed skill gap analysis',
      time: '5 days ago',
      icon: TrendingUp
    }
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">
          Welcome back, {user?.name || 'User'}!
        </h1>
        <p className="mt-2 text-gray-600">
          Here's your resume building and skill development overview.
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {stats.map((stat, index) => (
          <div key={index} className="card">
            <div className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-600">{stat.label}</p>
                  <p className="text-2xl font-semibold text-gray-900 mt-1">{stat.value}</p>
                </div>
                <div className="bg-primary-100 rounded-full p-3">
                  <TrendingUp className="w-6 h-6 text-primary-600" />
                </div>
              </div>
              <div className="mt-4">
                <span className={`text-sm font-medium ${
                  stat.changeType === 'positive' ? 'text-success-600' : 'text-error-600'
                }`}>
                  {stat.change}
                </span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="mb-8">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {quickActions.map((action, index) => (
            <Link
              key={index}
              to={action.link}
              className="card hover:shadow-medium transition-shadow duration-200 cursor-pointer group"
            >
              <div className="p-6">
                <div className={`${action.color} rounded-lg p-3 inline-block mb-4 group-hover:scale-110 transition-transform duration-200`}>
                  <action.icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{action.title}</h3>
                <p className="text-sm text-gray-600 mb-4">{action.description}</p>
                <div className="flex items-center text-primary-600 text-sm font-medium group-hover:text-primary-700">
                  Get Started
                  <ArrowRight className="w-4 h-4 ml-1 group-hover:translate-x-1 transition-transform duration-200" />
                </div>
              </div>
            </Link>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Recent Activity */}
        <div className="lg:col-span-2">
          <div className="card">
            <div className="card-header">
              <h3 className="font-semibold text-gray-900">Recent Activity</h3>
            </div>
            <div className="card-body">
              <div className="space-y-4">
                {recentActivity.map((activity, index) => (
                  <div key={index} className="flex items-start space-x-3">
                    <div className="bg-gray-100 rounded-full p-2">
                      <activity.icon className="w-4 h-4 text-gray-600" />
                    </div>
                    <div className="flex-1">
                      <p className="text-sm font-medium text-gray-900">{activity.title}</p>
                      <p className="text-xs text-gray-500 mt-1">{activity.time}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Learning Progress */}
        <div>
          <div className="card">
            <div className="card-header">
              <h3 className="font-semibold text-gray-900">Learning Progress</h3>
            </div>
            <div className="card-body">
              <div className="space-y-4">
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-900">React.js</span>
                    <span className="text-sm text-gray-600">75%</span>
                  </div>
                  <div className="progress-bar">
                    <div className="progress-fill" style={{ width: '75%' }}></div>
                  </div>
                </div>
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-900">AWS</span>
                    <span className="text-sm text-gray-600">45%</span>
                  </div>
                  <div className="progress-bar">
                    <div className="progress-fill" style={{ width: '45%' }}></div>
                  </div>
                </div>
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-900">TypeScript</span>
                    <span className="text-sm text-gray-600">30%</span>
                  </div>
                  <div className="progress-bar">
                    <div className="progress-fill" style={{ width: '30%' }}></div>
                  </div>
                </div>
              </div>
              <div className="mt-6">
                <Link
                  to="/learning"
                  className="btn btn-primary w-full"
                >
                  View Learning Path
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}