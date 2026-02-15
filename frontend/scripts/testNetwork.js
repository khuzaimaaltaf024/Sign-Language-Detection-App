/**
 * Network Diagnostic Tool for Supabase Connection
 * This helps diagnose "Failed to fetch" errors
 */

require('dotenv').config();
const https = require('https');
const { URL } = require('url');

const supabaseUrl = process.env.EXPO_PUBLIC_SUPABASE_URL;
const supabaseKey = process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY;

console.log('🌐 Network Diagnostic Tool');
console.log('==========================');

if (!supabaseUrl || !supabaseKey) {
  console.log('❌ Environment variables missing!');
  process.exit(1);
}

console.log(`\n📍 Testing connection to: ${supabaseUrl}`);

// Test 1: Basic URL reachability
const testBasicConnection = () => {
  return new Promise((resolve) => {
    try {
      const url = new URL(supabaseUrl);
      console.log(`\n1. Testing basic connectivity to ${url.hostname}...`);
      
      const options = {
        hostname: url.hostname,
        port: 443,
        path: '/rest/v1/',
        method: 'GET',
        headers: {
          'apikey': supabaseKey,
          'Authorization': `Bearer ${supabaseKey}`,
          'Content-Type': 'application/json'
        },
        timeout: 10000
      };

      const req = https.request(options, (res) => {
        console.log(`   Status: ${res.statusCode}`);
        console.log(`   Headers: ${JSON.stringify(res.headers, null, 2)}`);
        
        if (res.statusCode === 200 || res.statusCode === 404) {
          console.log('   ✅ Basic connection successful');
        } else if (res.statusCode === 401) {
          console.log('   ❌ Authentication failed - check your API key');
        } else {
          console.log(`   ⚠️  Unexpected status code: ${res.statusCode}`);
        }
        
        resolve(true);
      });

      req.on('error', (err) => {
        console.log(`   ❌ Connection failed: ${err.message}`);
        
        if (err.code === 'ENOTFOUND') {
          console.log('   💡 DNS resolution failed - check your Supabase URL');
        } else if (err.code === 'ECONNREFUSED') {
          console.log('   💡 Connection refused - Supabase might be down');
        } else if (err.code === 'ETIMEDOUT') {
          console.log('   💡 Connection timeout - check your internet connection');
        }
        
        resolve(false);
      });

      req.on('timeout', () => {
        console.log('   ❌ Request timeout');
        req.destroy();
        resolve(false);
      });

      req.end();
    } catch (err) {
      console.log(`   ❌ Invalid URL: ${err.message}`);
      resolve(false);
    }
  });
};

// Test 2: Supabase Auth endpoint
const testAuthEndpoint = () => {
  return new Promise((resolve) => {
    try {
      const url = new URL(supabaseUrl);
      console.log(`\n2. Testing Supabase auth endpoint...`);
      
      const options = {
        hostname: url.hostname,
        port: 443,
        path: '/auth/v1/settings',
        method: 'GET',
        headers: {
          'apikey': supabaseKey,
          'Authorization': `Bearer ${supabaseKey}`
        },
        timeout: 10000
      };

      const req = https.request(options, (res) => {
        let data = '';
        res.on('data', chunk => data += chunk);
        res.on('end', () => {
          console.log(`   Status: ${res.statusCode}`);
          
          if (res.statusCode === 200) {
            console.log('   ✅ Auth endpoint accessible');
            try {
              const settings = JSON.parse(data);
              console.log('   📋 Auth settings:', JSON.stringify(settings, null, 2));
            } catch (e) {
              console.log('   📋 Response received (not JSON)');
            }
          } else {
            console.log(`   ❌ Auth endpoint error: ${res.statusCode}`);
            console.log(`   Response: ${data}`);
          }
          
          resolve(res.statusCode === 200);
        });
      });

      req.on('error', (err) => {
        console.log(`   ❌ Auth endpoint failed: ${err.message}`);
        resolve(false);
      });

      req.on('timeout', () => {
        console.log('   ❌ Auth endpoint timeout');
        req.destroy();
        resolve(false);
      });

      req.end();
    } catch (err) {
      console.log(`   ❌ Auth test error: ${err.message}`);
      resolve(false);
    }
  });
};

// Run all tests
const runDiagnostics = async () => {
  console.log('\n🔍 Running network diagnostics...\n');
  
  const basicTest = await testBasicConnection();
  const authTest = await testAuthEndpoint();
  
  console.log('\n📊 Diagnostic Results:');
  console.log('======================');
  console.log(`Basic Connection: ${basicTest ? '✅ Pass' : '❌ Fail'}`);
  console.log(`Auth Endpoint: ${authTest ? '✅ Pass' : '❌ Fail'}`);
  
  if (!basicTest) {
    console.log('\n🔧 Troubleshooting Steps:');
    console.log('1. Verify your Supabase URL is correct');
    console.log('2. Check if your Supabase project is active');
    console.log('3. Test internet connectivity');
    console.log('4. Try accessing your Supabase dashboard in a browser');
  } else if (!authTest) {
    console.log('\n🔧 Troubleshooting Steps:');
    console.log('1. Check your Supabase anon key is correct');
    console.log('2. Verify the key has proper permissions');
    console.log('3. Check if auth is enabled in your Supabase project');
  } else {
    console.log('\n✅ Network connectivity looks good!');
    console.log('The "Failed to fetch" error might be in your app code.');
  }
};

runDiagnostics().catch(console.error);
