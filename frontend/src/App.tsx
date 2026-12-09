import { useAuth } from "./auth";
import { Alert, Layout, Loading } from "./components/ui";
import { LoginPage } from "./pages/LoginPage";

export function App() {
  const { token, me, isLoading, error, signOut } = useAuth();

  if (!token) return <LoginPage />;
  if (isLoading) {
    return (
      <Layout>
        <Loading />
      </Layout>
    );
  }
  if (error || !me) {
    return (
      <Layout>
        <Alert action={<button type="button" className="btn-secondary" onClick={signOut}>Sign in again</button>}>
          We couldn't load your account. {error?.message}
        </Alert>
      </Layout>
    );
  }

  return (
    <Layout>
      <h1 className="text-2xl font-semibold">Hello, {me.full_name.split(" ")[0]}</h1>
    </Layout>
  );
}
