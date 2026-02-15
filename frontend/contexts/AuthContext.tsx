import React, { createContext, useState, useEffect, useContext } from 'react';
import { supabase, isSupabaseConfigured } from '@/lib/supabase';
import { Session, User } from '@supabase/supabase-js';

interface AuthContextType {
  session: Session | null;
  user: User | null;
  loading: boolean;
  isConfigured: boolean;
  signUp: (email: string, password: string, fullName: string, userType: 'deaf' | 'hearing') => Promise<{ error: any }>;
  signIn: (email: string, password: string) => Promise<{ error: any }>;
  signOut: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Skip Supabase initialization if not configured
    if (!isSupabaseConfigured || !supabase) {
      console.log('⚠️ Supabase is not configured. Running in demo mode without authentication.');
      setLoading(false);
      return;
    }

    supabase.auth.getSession().then(({ data: { session } }) => {
      setSession(session);
      setUser(session?.user ?? null);
      setLoading(false);
    });

    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      (async () => {
        setSession(session);
        setUser(session?.user ?? null);
      })();
    });

    return () => subscription.unsubscribe();
  }, []);

  const signUp = async (email: string, password: string, fullName: string, userType: 'deaf' | 'hearing') => {
    if (!isSupabaseConfigured || !supabase) {
      return { error: { message: 'Authentication is not configured. Please set up Supabase credentials.' } };
    }

    try {
      console.log('🔐 Starting sign up process...');

      console.log('📧 Attempting Supabase auth sign up...');
      const { data, error } = await supabase.auth.signUp({
        email,
        password,
      });

      if (error) {
        console.error('❌ Auth sign up failed:', error);
        return { error };
      }

      console.log('✅ Auth sign up successful, creating profile...');

      if (data.user) {
        const { error: profileError } = await supabase
          .from('profiles')
          .insert([
            {
              id: data.user.id,
              full_name: fullName,
              user_type: userType,
            },
          ]);

        if (profileError) {
          console.error('❌ Profile creation failed:', profileError);
          return { error: profileError };
        }

        console.log('✅ Profile created successfully');
      }

      console.log('🎉 Sign up process completed successfully');
      return { error: null };
    } catch (error) {
      console.error('❌ Sign up process failed with exception:', error);
      return { error };
    }
  };

  const signIn = async (email: string, password: string) => {
    // Demo login - works without Supabase
    if (email === 'kaz@gmail.com' && password === '12345') {
      console.log('✅ Demo login successful!');
      const demoUser = { id: 'demo', email: 'kaz@gmail.com' } as User;
      setUser(demoUser);
      setSession({ user: demoUser } as Session);
      return { error: null };
    }

    if (!isSupabaseConfigured || !supabase) {
      return { error: { message: 'Authentication is not configured. Please set up Supabase credentials.' } };
    }

    try {
      console.log('🔐 Starting sign in process...');

      if (!email || !password) {
        console.error('❌ Email or password missing');
        return { error: { message: 'Email and password are required' } };
      }

      console.log('📧 Attempting Supabase auth sign in...');
      const { error } = await supabase.auth.signInWithPassword({
        email,
        password,
      });

      if (error) {
        console.error('❌ Sign in failed:', error);
        return { error };
      }

      console.log('✅ Sign in successful');
      return { error: null };
    } catch (error) {
      console.error('❌ Sign in process failed with exception:', error);
      return { error };
    }
  };

  const signOut = async () => {
    setSession(null);
    setUser(null);
    if (supabase) {
      await supabase.auth.signOut();
    }
  };

  return (
    <AuthContext.Provider
      value={{
        session,
        user,
        loading,
        isConfigured: isSupabaseConfigured,
        signUp,
        signIn,
        signOut,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
