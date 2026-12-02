/**
 * Authentication types
 *
 * ⚠️ DEV ONLY - The dev login system will be removed in production
 */

/**
 * Basic user data
 */
export type User = {
  id: string;
  email: string;
  name: string | null;
};

/**
 * Full user data (profile)
 */
export type UserProfile = User & {
  phone: string | null;
  birthDate: string | null;
  createdAt: string;
  lastLoginAt: string | null;
};

/**
 * Response of the user list (dev only)
 */
export type DevUsersResponse = {
  success: boolean;
  data: User[];
  total: number;
  warning?: string;
};

/**
 * Login response (dev only)
 */
export type DevLoginResponse = {
  success: boolean;
  data?: {
    token: string;
    user: User;
  };
  error?: string;
  warning?: string;
};

/**
 * Response of /me
 */
export type MeResponse = {
  success: boolean;
  data?: UserProfile;
  error?: string;
};

/**
 * Authentication state
 */
export type AuthState = {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
};

/**
 * Authentication context actions
 */
export type AuthActions = {
  login: (userId: string) => Promise<boolean>;
  logout: () => void;
  checkAuth: () => Promise<boolean>;
};

/**
 * Full authentication context
 */
export type AuthContextType = AuthState & AuthActions;

/**
 * localStorage key for the token
 */
export const AUTH_TOKEN_KEY = "b3_auth_token";

/**
 * localStorage key for user data
 */
export const AUTH_USER_KEY = "b3_auth_user";
