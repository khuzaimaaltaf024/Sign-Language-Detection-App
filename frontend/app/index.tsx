import { Redirect } from 'expo-router';

export default function Index() {
  // Always start at sign-in page - demo login will handle auth
  return <Redirect href="/(auth)/sign-in" />;
}
