import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { apiService } from '../utils/api';

const useAuthStore = create(
  persist(
    (set, get) => ({
      // State
      user: null,
      token: null,
      isAuthenticated: false,
      isLoading: true,

      // Actions
      login: async (credentials) => {
        try {
          set({ isLoading: true });

          const response = await apiService.auth.login(credentials);

          if (response.success) {
            const { access_token, user } = response.data;

            // Store token and user
            localStorage.setItem('auth_token', access_token);

            set({
              user,
              token: access_token,
              isAuthenticated: true,
              isLoading: false,
            });

            return { success: true, user };
          } else {
            set({ isLoading: false });
            return { success: false, message: response.message || 'Login failed' };
          }
        } catch (error) {
          set({ isLoading: false });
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

          if (response.success) {
            const { access_token, user } = response.data;

            // Store token and user
            localStorage.setItem('auth_token', access_token);

            set({
              user,
              token: access_token,
              isAuthenticated: true,
              isLoading: false,
            });

            return { success: true, user };
          } else {
            set({ isLoading: false });
            return { success: false, message: response.message || 'Registration failed' };
          }
        } catch (error) {
          set({ isLoading: false });
          return {
            success: false,
            message: error.response?.data?.detail || 'Registration failed'
          };
        }
      },

      logout: async () => {
        try {
          // Call logout endpoint (optional)
          await apiService.auth.logout();
        } catch (error) {
          // Continue with local logout even if API call fails
          console.error('Logout API call failed:', error);
        }

        // Clear local storage and state
        localStorage.removeItem('auth_token');
        localStorage.removeItem('user');

        set({
          user: null,
          token: null,
          isAuthenticated: false,
          isLoading: false,
        });
      },

      checkAuth: async () => {
        const token = localStorage.getItem('auth_token');

        if (!token) {
          set({
            user: null,
            token: null,
            isAuthenticated: false,
            isLoading: false,
          });
          return;
        }

        try {
          set({ isLoading: true });

          const response = await apiService.auth.getCurrentUser();

          if (response.success) {
            set({
              user: response.data,
              token,
              isAuthenticated: true,
              isLoading: false,
            });
          } else {
            // Token is invalid, clear it
            localStorage.removeItem('auth_token');
            localStorage.removeItem('user');

            set({
              user: null,
              token: null,
              isAuthenticated: false,
              isLoading: false,
            });
          }
        } catch (error) {
          // Token is invalid or API error, clear it
          localStorage.removeItem('auth_token');
          localStorage.removeItem('user');

          set({
            user: null,
            token: null,
            isAuthenticated: false,
            isLoading: false,
          });
        }
      },

      updateUser: (userData) => {
        set((state) => ({
          user: { ...state.user, ...userData }
        }));
      },

      // Refresh token if needed
      refreshToken: async () => {
        try {
          const response = await apiService.auth.refreshToken();

          if (response.success) {
            const { access_token } = response.data;
            localStorage.setItem('auth_token', access_token);

            set({ token: access_token });
            return true;
          }
        } catch (error) {
          console.error('Token refresh failed:', error);
          return false;
        }
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated,
      }),
      onRehydrateStorage: () => (state) => {
        // Check authentication on rehydration
        if (state) {
          state.checkAuth();
        }
      },
    }
  )
);

export { useAuthStore };