/**
 * Authentication Debug Utility
 * Use this to diagnose Supabase authentication issues
 */

import { supabase } from './supabase';

export const debugAuth = {
  /**
   * Check if environment variables are properly configured
   */
  checkEnvironment() {
    const url = process.env.EXPO_PUBLIC_SUPABASE_URL;
    const key = process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY;
    
    console.log('🔍 Environment Check:');
    console.log('- Supabase URL:', url ? '✅ Set' : '❌ Missing');
    console.log('- Supabase Key:', key ? '✅ Set' : '❌ Missing');
    
    if (url) {
      console.log('- URL Format:', url.startsWith('https://') ? '✅ Valid' : '❌ Invalid');
    }
    
    return { url: !!url, key: !!key };
  },

  /**
   * Test Supabase connection
   */
  async testConnection() {
    console.log('🔗 Testing Supabase Connection...');
    
    try {
      // Test basic connection
      const { data, error } = await supabase
        .from('profiles')
        .select('count')
        .limit(1);
      
      if (error) {
        console.error('❌ Connection Error:', error.message);
        return false;
      }
      
      console.log('✅ Connection successful');
      return true;
    } catch (err) {
      console.error('❌ Connection failed:', err);
      return false;
    }
  },

  /**
   * Test authentication setup
   */
  async testAuth() {
    console.log('🔐 Testing Auth Setup...');
    
    try {
      // Check current session
      const { data: { session }, error } = await supabase.auth.getSession();
      
      if (error) {
        console.error('❌ Auth Error:', error.message);
        return false;
      }
      
      console.log('✅ Auth system accessible');
      console.log('- Current session:', session ? 'Active' : 'None');
      
      return true;
    } catch (err) {
      console.error('❌ Auth test failed:', err);
      return false;
    }
  },

  /**
   * Run all diagnostic tests
   */
  async runDiagnostics() {
    console.log('🚀 Running Authentication Diagnostics...');
    console.log('=====================================');
    
    const envCheck = this.checkEnvironment();
    
    if (!envCheck.url || !envCheck.key) {
      console.log('❌ Environment variables missing. Please check your .env file.');
      return false;
    }
    
    const connectionTest = await this.testConnection();
    if (!connectionTest) {
      console.log('❌ Cannot connect to Supabase. Check your URL and network.');
      return false;
    }
    
    const authTest = await this.testAuth();
    if (!authTest) {
      console.log('❌ Auth system not working properly.');
      return false;
    }
    
    console.log('✅ All diagnostics passed! Authentication should work.');
    return true;
  },

  /**
   * Test sign up process (without actually creating account)
   */
  async testSignUpValidation(email: string, password: string) {
    console.log('📝 Testing Sign Up Validation...');
    
    // Basic validation
    if (!email || !password) {
      console.log('❌ Email or password missing');
      return false;
    }
    
    if (password.length < 6) {
      console.log('❌ Password too short (minimum 6 characters)');
      return false;
    }
    
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      console.log('❌ Invalid email format');
      return false;
    }
    
    console.log('✅ Sign up validation passed');
    return true;
  }
};

// Export for easy import
export default debugAuth;
