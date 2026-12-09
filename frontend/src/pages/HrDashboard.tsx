import { keepPreviousData, useQuery } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { useSearchParams } from "react-router";

import { ApiError, api } from "../services/api";
import { Alert, Card, Loading } from "../components/ui";
import type { Overview } from "../domain/types";

function monthLabel(month: string) {
  const [year, m] = month.split("-").map(Number);
  return new Date(Date.UTC(year!, m! - 1, 1)).toLocaleDateString("en-US", {
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });
}

function Stat({ label, children, note }: { label: string; children: ReactNode; note?: ReactNode }) {
  return (
    <Card>
      <h3 className="text-sm font-medium text-slate-600">{label}</h3>
      <div className="mt-2 text-3xl font-semibold tabular-nums text-slate-900">{children}</div>
      {note && <p className="mt-2 text-sm text-slate-600">{note}</p>}
    </Card>
  );
}

function Stats({ data }: { data: Overview }) {
  return (
    <div className="grid gap-4 sm:grid-cols-3">
      <Stat
        label="Average wellbeing score"
        note={
          data.average_withheld
            ? `Shown only when at least ${data.minimum_respondents} employees respond, to protect anonymity.`
            : "Out of 100, using each employee's latest submitted check-in this month."
        }
      >
        {data.average_withheld ? (
          <span className="text-xl text-slate-700">Insufficient responses</span>
        ) : (
          data.average_score?.toFixed(1)
        )}
      </Stat>
      <Stat label="Respondents" note={`of ${data.eligible_employees} eligible employees`}>
        {data.respondents}
      </Stat>
      <Stat label="Participation rate">
        {data.participation_percent === null ? (
          <span className="text-xl text-slate-700">No eligible employees</span>
        ) : (
          `${data.participation_percent.toFixed(1)}%`
        )}
      </Stat>
    </div>
  );
}

export function HrDashboard() {
  const [params, setParams] = useSearchParams();
  const teamId = Number(params.get("team")) || null;

  const teams = useQuery({ queryKey: ["teams"], queryFn: api.teams });
  const overview = useQuery({
    queryKey: ["overview", teamId],
    queryFn: () => api.overview(teamId),
    placeholderData: keepPreviousData,
  });

  function selectTeam(value: string) {
    setParams(value ? { team: value } : {}, { replace: true });
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Wellbeing overview</h1>
          <p className="text-slate-600">
            {overview.data ? `${overview.data.organization_name} · ${monthLabel(overview.data.reporting_month)}` : " "}
          </p>
        </div>
        <div className="space-y-1 sm:w-64">
          <label htmlFor="team" className="block text-sm font-medium">
            Team
          </label>
          <select
            id="team"
            className="input"
            value={teamId ?? ""}
            onChange={(e) => selectTeam(e.target.value)}
            disabled={teams.isPending || teams.isError}
          >
            <option value="">Whole organization</option>
            {teams.data?.map((t) => (
              <option key={t.id} value={t.id}>
                {t.name}
              </option>
            ))}
          </select>
          {teams.isError && <p className="text-sm text-red-700">Teams couldn't be loaded.</p>}
        </div>
      </div>

      {overview.isPending ? (
        <Loading label="Loading results…" />
      ) : overview.isError ? (
        overview.error instanceof ApiError && overview.error.status === 404 ? (
          <Alert action={<button type="button" className="btn-secondary" onClick={() => selectTeam("")}>Show whole organization</button>}>
            That team isn't part of your organization.
          </Alert>
        ) : (
          <Alert action={<button type="button" className="btn-secondary" onClick={() => overview.refetch()}>Try again</button>}>
            We couldn't load the results. {overview.error.message}
          </Alert>
        )
      ) : (
        <div aria-busy={overview.isFetching} className={overview.isPlaceholderData ? "opacity-60 transition-opacity" : ""}>
          <h2 className="sr-only">{overview.data.team ? overview.data.team.name : "Whole organization"}</h2>
          <Stats data={overview.data} />
        </div>
      )}

      <p className="text-sm text-slate-600">
        Results are aggregated. Individual answers and scores are never shown to HR. Drafts are not counted.
      </p>
    </div>
  );
}
