import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router";

import { api } from "../services/api";
import { useAuth } from "../services/auth";
import { CheckinForm } from "../components/CheckinForm";
import { Alert, Card, Loading, formatDate } from "../components/ui";

export function EmployeePage() {
  const { me } = useAuth();
  const queryClient = useQueryClient();
  const checkins = useQuery({ queryKey: ["checkins"], queryFn: api.checkins });
  const start = useMutation({
    mutationFn: api.startCheckin,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["checkins"] }),
  });

  if (checkins.isPending) return <Loading label="Loading your check-ins…" />;
  if (checkins.isError) {
    return (
      <Alert action={<button type="button" className="btn-secondary" onClick={() => checkins.refetch()}>Try again</button>}>
        We couldn't load your check-ins. {checkins.error.message}
      </Alert>
    );
  }

  const { draft, submitted } = checkins.data;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Hello, {me?.full_name.split(" ")[0]}</h1>

      <Card>
        {draft ? (
          <CheckinForm key={draft.id} draft={draft} />
        ) : (
          <div className="space-y-3">
            <h2 className="text-lg font-semibold">New check-in</h2>
            <p className="text-slate-600">Three short questions about how you're doing. It takes about a minute.</p>
            {start.isError && <Alert>We couldn't start a check-in. {start.error.message}</Alert>}
            <button type="button" className="btn-primary" disabled={start.isPending} onClick={() => start.mutate()}>
              {start.isPending ? "Starting…" : "Start a check-in"}
            </button>
          </div>
        )}
      </Card>

      <Card>
        <h2 className="mb-3 text-lg font-semibold">Your submitted check-ins</h2>
        {submitted.length === 0 ? (
          <p className="text-slate-600">You haven't submitted a check-in yet.</p>
        ) : (
          <ul className="divide-y divide-slate-200">
            {submitted.map((c) => (
              <li key={c.id}>
                <Link
                  to={`/checkins/${c.id}`}
                  className="flex items-center justify-between gap-4 py-3 hover:text-teal-800 focus-visible:outline-2 focus-visible:outline-teal-700"
                >
                  <span>{formatDate(c.submitted_at!)}</span>
                  <span className="font-semibold tabular-nums">Score {c.score?.toFixed(1)}</span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
