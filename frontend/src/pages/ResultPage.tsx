import { useQuery } from "@tanstack/react-query";
import { Link, useLocation, useParams } from "react-router";

import { ApiError, api } from "../services/api";
import { Alert, Card, Loading, formatDate } from "../components/ui";
import { QUESTIONS } from "../domain/questions";

export function ResultPage() {
  const id = Number(useParams().id);
  const location = useLocation();
  const justSubmitted = (location.state as { justSubmitted?: boolean } | null)?.justSubmitted === true;
  const checkin = useQuery({ queryKey: ["checkin", id], queryFn: () => api.checkin(id), enabled: Number.isInteger(id) });

  const back = (
    <Link to="/" className="text-sm font-medium text-teal-800 underline-offset-2 hover:underline">
      ← Back to my check-ins
    </Link>
  );

  if (!Number.isInteger(id) || (checkin.error instanceof ApiError && checkin.error.status === 404)) {
    return (
      <div className="space-y-4">
        {back}
        <Alert>This check-in doesn't exist or isn't yours.</Alert>
      </div>
    );
  }
  if (checkin.isPending) return <Loading />;
  if (checkin.isError) {
    return (
      <div className="space-y-4">
        {back}
        <Alert action={<button type="button" className="btn-secondary" onClick={() => checkin.refetch()}>Try again</button>}>
          We couldn't load this check-in. {checkin.error.message}
        </Alert>
      </div>
    );
  }

  const c = checkin.data;
  if (c.status !== "submitted") {
    return (
      <div className="space-y-4">
        {back}
        <Alert tone="info">This check-in hasn't been submitted yet.</Alert>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {back}
      {justSubmitted && <Alert tone="success">Check-in submitted. Thank you.</Alert>}
      <Card>
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <h1 className="text-xl font-semibold">Check-in result</h1>
            <p className="text-sm text-slate-600">Submitted {formatDate(c.submitted_at!)}</p>
          </div>
          <p className="text-right">
            <span className="block text-sm text-slate-600">Wellbeing score</span>
            <span className="text-4xl font-semibold tabular-nums text-teal-800">{c.score?.toFixed(1)}</span>
            <span className="text-slate-600"> / 100</span>
          </p>
        </div>
        <dl className="mt-6 divide-y divide-slate-200">
          {QUESTIONS.map((q) => (
            <div key={q.key} className="flex items-center justify-between gap-4 py-3">
              <dt>{q.text}</dt>
              <dd className="font-semibold tabular-nums">{c[q.key]} / 10</dd>
            </div>
          ))}
        </dl>
        <p className="mt-4 text-sm text-slate-600">
          The score is the average of your three answers multiplied by 10. Submitted check-ins can't be edited. This is
          not a clinical or diagnostic measure.
        </p>
      </Card>
    </div>
  );
}
