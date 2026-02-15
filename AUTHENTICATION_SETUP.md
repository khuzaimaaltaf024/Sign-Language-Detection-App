# Authentication Setup Guide

Your frontend uses Supabase for authentication. Here's how to fix the sign up/sign in issues:

## 🔧 Quick Fix Steps

### 1. Set Up Supabase Project (if not done)
1. Go to [https://supabase.com](https://supabase.com)
2. Create a new project or use existing one
3. Wait for project to be ready (takes ~2 minutes)

### 2. Configure Environment Variables
1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Get your Supabase credentials:
   - Go to your Supabase project dashboard
   - Navigate to Settings → API
   - Copy the Project URL and anon/public key

3. Edit `.env` file and replace the placeholder values:
   ```
   EXPO_PUBLIC_SUPABASE_URL=https://your-project-ref.supabase.co
   EXPO_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
   ```

### 3. Apply Database Migrations
Run this SQL in your Supabase SQL Editor (Dashboard → SQL Editor):

```sql
-- Enable Row Level Security
ALTER TABLE auth.users ENABLE ROW LEVEL SECURITY;

-- Run the migration file
-- Copy and paste the contents of: supabase/migrations/20251019162328_create_sign_language_platform_schema.sql
```

### 4. Enable Authentication in Supabase
1. Go to Authentication → Settings in your Supabase dashboard
2. Make sure "Enable email confirmations" is configured as needed
3. Set up any additional auth providers if desired

### 5. Test the Setup
1. Restart your Expo development server:
   ```bash
   npx expo start
   ```
2. Try signing up with a new account
3. Check Supabase dashboard → Authentication → Users to see if user was created

## 🐛 Common Issues & Solutions

### Issue: "Invalid API key" or "Project not found"
- **Solution**: Double-check your EXPO_PUBLIC_SUPABASE_URL and EXPO_PUBLIC_SUPABASE_ANON_KEY in `.env`

### Issue: "relation 'profiles' does not exist"
- **Solution**: Apply the database migration in Supabase SQL Editor

### Issue: Authentication works but profile creation fails
- **Solution**: Check Row Level Security policies in Supabase dashboard

### Issue: Network errors
- **Solution**: Ensure your device/emulator has internet access and can reach supabase.co

## 🔍 Debugging Steps

1. **Check Environment Variables**:
   ```javascript
   console.log('Supabase URL:', process.env.EXPO_PUBLIC_SUPABASE_URL);
   console.log('Supabase Key:', process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY?.substring(0, 20) + '...');
   ```

2. **Test Supabase Connection**:
   Add this to your AuthContext to test the connection:
   ```javascript
   useEffect(() => {
     const testConnection = async () => {
       try {
         const { data, error } = await supabase.from('profiles').select('count');
         console.log('Supabase connection test:', { data, error });
       } catch (err) {
         console.error('Supabase connection failed:', err);
       }
     };
     testConnection();
   }, []);
   ```

3. **Check Browser/Expo Console**:
   Look for error messages in the development console

## 📱 Current Authentication Flow

1. User fills sign-up form (name, email, password, user type)
2. `AuthContext.signUp()` calls `supabase.auth.signUp()`
3. If successful, creates profile in `profiles` table
4. User is automatically signed in
5. App navigates to main tabs

The authentication is working correctly in the code - the issue is likely configuration!
