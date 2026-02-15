const { getDefaultConfig } = require('expo/metro-config');

/** @type {import('expo/metro-config').MetroConfig} */
const config = getDefaultConfig(__dirname);

// Add resolver configuration to handle Supabase dependencies
config.resolver.alias = {
  ...config.resolver.alias,
  // Fix for Supabase realtime-js module resolution
  '@supabase/node-fetch': require.resolve('@supabase/node-fetch'),
};

// Add platform extensions for better cross-platform support
config.resolver.platforms = ['native', 'web', 'ios', 'android'];

// Configure transformer for better handling of dependencies
config.transformer.getTransformOptions = async () => ({
  transform: {
    experimentalImportSupport: false,
    inlineRequires: true,
  },
});

// Add resolver configuration for node modules
config.resolver.nodeModulesPaths = [
  require('path').resolve(__dirname, 'node_modules'),
];

module.exports = config;
