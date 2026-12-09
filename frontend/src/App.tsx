import { Navigate, Route, Routes } from "react-router";

import { useAuth } from "./services/auth";
import { Alert, Layout, Loading } from "./components/ui";
import { EmployeePage } from "./pages/EmployeePage";
import { HrDashboard } from "./pages/HrDashboard";
import { LoginPage } from "./pages/LoginPage";
import { ResultPage } from "./pages/ResultPage";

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
      <Routes>
        {me.role === "employee" ? (
          <>
            <Route path="/" element={<EmployeePage />} />
            <Route path="/checkins/:id" element={<ResultPage />} />
          </>
        ) : (
          <Route path="/" element={<HrDashboard />} />
        )}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  );
}
