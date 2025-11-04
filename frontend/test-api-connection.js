/**
 * Quick test to verify frontend can connect to backend
 * Run this in browser console on localhost:3000
 */

// Test 1: Check API connection
fetch('http://127.0.0.1:8080/health')
  .then(res => res.json())
  .then(data => console.log('✅ Backend Health:', data))
  .catch(err => console.error('❌ Backend connection failed:', err));

// Test 2: Test login endpoint
fetch('http://127.0.0.1:8080/api/auth/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    email: 'ashwini.test@example.com',
    password: 'password123'
  })
})
  .then(res => res.json())
  .then(data => {
    console.log('✅ Login Response:', data);
    console.log('Token:', data.access_token);
    console.log('User:', data.user);
  })
  .catch(err => console.error('❌ Login failed:', err));

// Test 3: Check local storage after login attempt
setTimeout(() => {
  console.log('Token in storage:', localStorage.getItem('auth_token'));
  console.log('User in storage:', localStorage.getItem('user'));
}, 2000);
