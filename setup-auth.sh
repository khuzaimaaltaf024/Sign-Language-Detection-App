#!/bin/bash

# Authentication Setup Script for Sign Language App
# This script helps you set up Supabase authentication

echo "🚀 Setting up Authentication for Sign Language App"
echo "=================================================="

# Check if we're in the right directory
if [ ! -f "frontend/package.json" ]; then
    echo "❌ Please run this script from the project root directory"
    exit 1
fi

cd frontend

echo ""
echo "1. Checking environment setup..."

# Check if .env exists
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo "📝 Creating .env from .env.example..."
        cp .env.example .env
        echo "✅ .env file created"
    else
        echo "❌ .env.example not found"
        exit 1
    fi
else
    echo "✅ .env file exists"
fi

echo ""
echo "2. Checking dependencies..."

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
else
    echo "✅ Dependencies installed"
fi

echo ""
echo "3. Testing authentication setup..."

# Run the test script
if [ -f "scripts/testAuth.js" ]; then
    node scripts/testAuth.js
else
    echo "❌ Test script not found"
fi

echo ""
echo "🎯 Next Steps:"
echo "=============="
echo ""
echo "1. 📝 Edit frontend/.env and add your Supabase credentials:"
echo "   - Get them from: https://app.supabase.com/project/YOUR_PROJECT/settings/api"
echo "   - EXPO_PUBLIC_SUPABASE_URL=https://your-project.supabase.co"
echo "   - EXPO_PUBLIC_SUPABASE_ANON_KEY=your_anon_key_here"
echo ""
echo "2. 🗄️ Apply database migration in Supabase:"
echo "   - Go to your Supabase dashboard → SQL Editor"
echo "   - Copy and paste the contents of:"
echo "     frontend/supabase/migrations/20251019162328_create_sign_language_platform_schema.sql"
echo "   - Run the SQL to create the profiles table"
echo ""
echo "3. 🚀 Start the app:"
echo "   cd frontend && npx expo start"
echo ""
echo "4. 🧪 Test authentication:"
echo "   - Try signing up with a test email"
echo "   - Check the console for diagnostic messages"
echo "   - Look for ✅ or ❌ indicators in the logs"
echo ""
echo "📚 For detailed troubleshooting, see: AUTHENTICATION_SETUP.md"
