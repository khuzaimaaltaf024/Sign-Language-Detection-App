/**
 * Authentication Test Script
 * Run this to test your Supabase authentication setup
 * 
 * Usage: node scripts/testAuth.js
 */

// Load environment variables
require('dotenv').config();

// Simple test without React Native dependencies
const testAuthSetup = () => {
  console.log('🧪 Testing Authentication Setup');
  console.log('================================');
  
  // Check environment variables
  const supabaseUrl = process.env.EXPO_PUBLIC_SUPABASE_URL;
  const supabaseKey = process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY;
  
  console.log('\n1. Environment Variables:');
  console.log(`   EXPO_PUBLIC_SUPABASE_URL: ${supabaseUrl ? '✅ Set' : '❌ Missing'}`);
  console.log(`   EXPO_PUBLIC_SUPABASE_ANON_KEY: ${supabaseKey ? '✅ Set' : '❌ Missing'}`);
  
  if (!supabaseUrl || !supabaseKey) {
    console.log('\n❌ Environment variables are missing!');
    console.log('📝 To fix this:');
    console.log('   1. Copy .env.example to .env');
    console.log('   2. Add your Supabase project URL and anon key');
    console.log('   3. Get these from: https://app.supabase.com/project/YOUR_PROJECT/settings/api');
    return false;
  }
  
  // Validate URL format
  if (!supabaseUrl.startsWith('https://')) {
    console.log('\n❌ Invalid Supabase URL format!');
    console.log('   URL should start with https://');
    return false;
  }
  
  // Validate key format (JWT should start with eyJ)
  if (!supabaseKey.startsWith('eyJ')) {
    console.log('\n❌ Invalid Supabase anon key format!');
    console.log('   Key should be a JWT token starting with "eyJ"');
    return false;
  }
  
  console.log('\n✅ Environment setup looks good!');
  
  console.log('\n2. Next Steps:');
  console.log('   📱 Start your Expo app: npx expo start');
  console.log('   🔍 Check the console for diagnostic messages');
  console.log('   📝 Try signing up with a test account');
  console.log('   🎯 Look for detailed logs in the app console');
  
  return true;
};

// Run the test
testAuthSetup();
