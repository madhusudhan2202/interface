import React, { useState, useEffect, useContext, createContext } from 'react';
import './App.css';

// Create Auth Context
const AuthContext = createContext();

const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Auth Provider Component
const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    const userRole = localStorage.getItem('userRole');
    const userId = localStorage.getItem('userId');
    
    if (token && userRole && userId) {
      setUser({ token, role: userRole, id: userId });
    }
    setLoading(false);
  }, []);

  const login = (token, role, userId) => {
    localStorage.setItem('token', token);
    localStorage.setItem('userRole', role);
    localStorage.setItem('userId', userId);
    setUser({ token, role, id: userId });
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('userRole');
    localStorage.removeItem('userId');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

// Login Component
const LoginForm = ({ onLogin }) => {
  const [formData, setFormData] = useState({ email: '', password: '' });
  const [isLogin, setIsLogin] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const endpoint = isLogin ? '/api/login' : '/api/register';
      const payload = isLogin ? formData : { ...formData, username: formData.email.split('@')[0] };

      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      const data = await response.json();

      if (response.ok) {
        onLogin(data.access_token, data.user_role, data.user_id);
      } else {
        setError(data.detail || 'Authentication failed');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
      <div className="bg-white p-8 rounded-2xl shadow-xl w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-800 mb-2">LMS Analytics</h1>
          <p className="text-gray-600">Welcome to your learning dashboard</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Email</label>
            <input
              type="email"
              required
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
              placeholder="Enter your email"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Password</label>
            <input
              type="password"
              required
              value={formData.password}
              onChange={(e) => setFormData({ ...formData, password: e.target.value })}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
              placeholder="Enter your password"
            />
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all font-medium"
          >
            {loading ? 'Please wait...' : isLogin ? 'Sign In' : 'Sign Up'}
          </button>

          <div className="text-center">
            <button
              type="button"
              onClick={() => setIsLogin(!isLogin)}
              className="text-blue-600 hover:text-blue-800 text-sm font-medium"
            >
              {isLogin ? "Don't have an account? Sign up" : 'Already have an account? Sign in'}
            </button>
          </div>
        </form>

        <div className="mt-6 p-4 bg-gray-50 rounded-lg">
          <p className="text-sm text-gray-600 mb-2">Demo Accounts:</p>
          <p className="text-xs text-gray-500">Admin: admin@demo.com / password</p>
          <p className="text-xs text-gray-500">User: user@demo.com / password</p>
        </div>
      </div>
    </div>
  );
};

// Chart Components
const BarChart = ({ data, title, xKey, yKey, color = "bg-blue-500" }) => {
  const maxValue = Math.max(...data.map(item => item[yKey]));

  return (
    <div className="bg-white p-6 rounded-xl shadow-lg">
      <h3 className="text-xl font-semibold text-gray-800 mb-4">{title}</h3>
      <div className="space-y-3">
        {data.slice(0, 10).map((item, index) => (
          <div key={index} className="flex items-center">
            <div className="w-24 text-sm text-gray-600 truncate">{item[xKey]}</div>
            <div className="flex-1 mx-3">
              <div className="bg-gray-200 rounded-full h-4 relative">
                <div
                  className={`${color} h-4 rounded-full flex items-center justify-end pr-2`}
                  style={{ width: `${(item[yKey] / maxValue) * 100}%` }}
                >
                  <span className="text-xs text-white font-medium">{item[yKey]}</span>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

const PieChart = ({ data, title, labelKey, valueKey }) => {
  const total = data.reduce((sum, item) => sum + item[valueKey], 0);
  const colors = ['bg-blue-500', 'bg-green-500', 'bg-yellow-500', 'bg-red-500', 'bg-purple-500'];

  return (
    <div className="bg-white p-6 rounded-xl shadow-lg">
      <h3 className="text-xl font-semibold text-gray-800 mb-4">{title}</h3>
      <div className="space-y-3">
        {data.map((item, index) => (
          <div key={index} className="flex items-center justify-between">
            <div className="flex items-center">
              <div className={`w-4 h-4 ${colors[index % colors.length]} rounded mr-3`}></div>
              <span className="text-sm text-gray-700">{item[labelKey]}</span>
            </div>
            <div className="text-right">
              <div className="text-sm font-medium text-gray-800">{item[valueKey]}</div>
              <div className="text-xs text-gray-500">{((item[valueKey] / total) * 100).toFixed(1)}%</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

// Statistics Card Component
const StatCard = ({ title, value, subtitle, icon, color = "bg-blue-500" }) => (
  <div className="bg-white p-6 rounded-xl shadow-lg">
    <div className="flex items-center justify-between">
      <div>
        <p className="text-sm font-medium text-gray-600">{title}</p>
        <p className="text-3xl font-bold text-gray-900">{value}</p>
        {subtitle && <p className="text-sm text-gray-500 mt-1">{subtitle}</p>}
      </div>
      <div className={`${color} p-3 rounded-lg text-white`}>
        {icon}
      </div>
    </div>
  </div>
);

// File Upload Component
const FileUpload = ({ onUpload }) => {
  const [uploading, setUploading] = useState(false);
  const { user } = useAuth();

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/import-excel`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${user.token}`,
        },
        body: formData,
      });

      const result = await response.json();
      if (response.ok) {
        onUpload(result);
      } else {
        alert(`Upload failed: ${result.detail}`);
      }
    } catch (error) {
      alert('Upload failed: Network error');
    } finally {
      setUploading(false);
    }
  };

  if (user.role !== 'admin') return null;

  return (
    <div className="bg-white p-6 rounded-xl shadow-lg mb-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">Import LMS Data</h3>
      <div className="flex items-center space-x-4">
        <input
          type="file"
          accept=".xlsx,.xls"
          onChange={handleFileUpload}
          disabled={uploading}
          className="file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
        />
        {uploading && <span className="text-blue-600">Uploading...</span>}
      </div>
    </div>
  );
};

// Main Dashboard Component
const Dashboard = () => {
  const { user, logout } = useAuth();
  const [dashboardData, setDashboardData] = useState({
    overview: {},
    popularCourses: [],
    completionRates: [],
    timeAnalysis: [],
    deviceUsage: [],
    timeSeries: []
  });
  const [loading, setLoading] = useState(true);
  const [ws, setWs] = useState(null);

  useEffect(() => {
    fetchDashboardData();
    connectWebSocket();

    return () => {
      if (ws) ws.close();
    };
  }, [user]);

  const connectWebSocket = () => {
    if (!user) return;

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/${user.id}`;
    
    const websocket = new WebSocket(wsUrl);
    
    websocket.onopen = () => {
      console.log('WebSocket connected');
    };
    
    websocket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'data_updated') {
        fetchDashboardData();
      }
    };
    
    websocket.onerror = (error) => {
      console.log('WebSocket error:', error);
    };

    setWs(websocket);
  };

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      const endpoints = [
        '/api/analytics/overview',
        '/api/analytics/popular-courses',
        '/api/analytics/completion-rates',
        '/api/analytics/time-analysis',
        '/api/analytics/device-usage',
        '/api/analytics/time-series'
      ];

      const responses = await Promise.all(
        endpoints.map(endpoint =>
          fetch(`${process.env.REACT_APP_BACKEND_URL}${endpoint}`, {
            headers: { 'Authorization': `Bearer ${user.token}` },
          }).then(res => res.json())
        )
      );

      setDashboardData({
        overview: responses[0],
        popularCourses: responses[1],
        completionRates: responses[2],
        timeAnalysis: responses[3],
        deviceUsage: responses[4],
        timeSeries: responses[5]
      });
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDataUpload = (result) => {
    alert(result.message);
    fetchDashboardData();
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold text-gray-900">LMS Analytics</h1>
              <span className="ml-3 px-2 py-1 bg-blue-100 text-blue-800 text-xs font-medium rounded">
                {user.role === 'admin' ? 'Admin Dashboard' : 'Personal Dashboard'}
              </span>
            </div>
            <button
              onClick={logout}
              className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 transition-colors"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* File Upload (Admin Only) */}
        <FileUpload onUpload={handleDataUpload} />

        {/* Overview Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <StatCard
            title="Total Activities"
            value={dashboardData.overview.total_activities || 0}
            icon="📊"
            color="bg-blue-500"
          />
          {user.role === 'admin' && (
            <StatCard
              title="Unique Users"
              value={dashboardData.overview.unique_users || 0}
              icon="👥"
              color="bg-green-500"
            />
          )}
          <StatCard
            title="Unique Courses"
            value={dashboardData.overview.unique_courses || 0}
            icon="📚"
            color="bg-purple-500"
          />
          <StatCard
            title="Completion Rate"
            value={`${dashboardData.overview.completion_rate || 0}%`}
            icon="✅"
            color="bg-yellow-500"
          />
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <BarChart
            data={dashboardData.popularCourses}
            title="Most Popular Courses"
            xKey="course"
            yKey="enrollments"
            color="bg-blue-500"
          />
          
          <PieChart
            data={dashboardData.completionRates}
            title="Completion Status Distribution"
            labelKey="status"
            valueKey="count"
          />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <BarChart
            data={dashboardData.timeAnalysis}
            title="Time Spent by Course (Hours)"
            xKey="course"
            yKey="total_time"
            color="bg-green-500"
          />
          
          <PieChart
            data={dashboardData.deviceUsage}
            title="Device Usage Distribution"
            labelKey="device"
            valueKey="count"
          />
        </div>

        {/* Time Series Chart */}
        {dashboardData.timeSeries.length > 0 && (
          <div className="bg-white p-6 rounded-xl shadow-lg">
            <h3 className="text-xl font-semibold text-gray-800 mb-4">Course Access Trends</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-4">
              {dashboardData.timeSeries.slice(-12).map((item, index) => (
                <div key={index} className="text-center p-4 bg-gray-50 rounded-lg">
                  <div className="text-lg font-bold text-gray-900">{item.count}</div>
                  <div className="text-sm text-gray-600">{item.year}-{String(item.month).padStart(2, '0')}</div>
                  <div className="text-xs text-gray-500">{item.total_time}h total</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Real-time Status */}
        <div className="mt-6 bg-white p-4 rounded-lg shadow-sm">
          <div className="flex items-center">
            <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse mr-2"></div>
            <span className="text-sm text-gray-600">Live dashboard - updates in real-time</span>
          </div>
        </div>
      </main>
    </div>
  );
};

// Main App Component
function App() {
  const { user, login, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="App">
      {user ? <Dashboard /> : <LoginForm onLogin={login} />}
    </div>
  );
}

// Wrap App with AuthProvider
export default function AppWithAuth() {
  return (
    <AuthProvider>
      <App />
    </AuthProvider>
  );
}