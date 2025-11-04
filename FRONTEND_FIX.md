# Frontend Login Fix Guide

## Problem
Frontend login fails even though backend API works with curl.

## Root Causes
1. **API URL Mismatch**: Frontend uses port 8000, backend runs on port 8080
2. **Response Format Mismatch**: Frontend expects wrapped response, backend returns direct response

## Solutions

### 1. Update Frontend API URL (ALREADY DONE ✅)
File: `.env`
```
REACT_APP_API_URL=http://127.0.0.1:8080
```

### 2. Fix Auth Store Response Handling

Update `src/stores/authStore.js` - Replace the login and register functions:

```javascript
login: async (credentials) => {
  try {
    set({ isLoading: true });
    
    const response = await apiService.auth.login(credentials);
    
    // Backend returns: { access_token, token_type, user }
    const { access_token, user } = response;
    
    localStorage.setItem('auth_token', access_token);
    localStorage.setItem('user', JSON.stringify(user));
    
    set({
      user,
      token: access_token,
      isAuthenticated: true,
      isLoading: false,
    });
    
    return { success: true, user };
  } catch (error) {
    set({ isLoading: false });
    console.error('Login error:', error);
    return {
      success: false,
      message: error.response?.data?.detail || 'Login failed'
    };
  }
},

register: async (userData) => {
  try {
    set({ isLoading: true });
    
    const response = await apiService.auth.register(userData);
    
    // Backend returns: { access_token, token_type, user }
    const { access_token, user } = response;
    
    localStorage.setItem('auth_token', access_token);
    localStorage.setItem('user', JSON.stringify(user));
    
    set({
      user,
      token: access_token,
      isAuthenticated: true,
      isLoading: false,
    });
    
    return { success: true, user };
  } catch (error) {
    set({ isLoading: false });
    console.error('Registration error:', error);
    return {
      success: false,
      message: error.response?.data?.detail || 'Registration failed'
    };
  }
},
```

### 3. Backend Curl Commands (for Testing)

Add to `app.py` route docstrings:

**Login:**
```bash
curl -X POST "http://127.0.0.1:8080/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"ashwini.test@example.com","password":"password123"}'
```

**Register:**
```bash
curl -X POST "http://127.0.0.1:8080/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","email":"john@example.com","password":"password123"}'
```

**Upload Resume:**
```bash
curl -X POST "http://127.0.0.1:8080/api/resume/upload" \
  -F "file=@C:/Users/Ashwini Kumar/Downloads/AshwiniKumarResume.pdf" \
  -F "user_id=1"
```

## Testing

1. **Stop frontend if running**
2. **Update authStore.js** with the code above
3. **Restart frontend**: `npm start`
4. **Test login** from browser

## Response Format Reference

**Backend Returns:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {
    "id": 3,
    "name": "Ashwini Kumar",
    "email": "ashwini.test@example.com",
    "is_active": true
  }
}
```

**Frontend Expects:** Direct access to `access_token` and `user` (no nested `data` or `success` wrapper)
