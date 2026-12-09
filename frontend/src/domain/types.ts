export type Role = "employee" | "hr";

export type Me = {
  full_name: string;
  email: string;
  role: Role;
  organization_name: string;
  team_name: string | null;
};

export type Checkin = {
  id: number;
  status: "draft" | "submitted";
  connected: number | null;
  supported: number | null;
  workload: number | null;
  score: number | null;
  updated_at: string;
  submitted_at: string | null;
};

export type CheckinList = { draft: Checkin | null; submitted: Checkin[] };

export type Team = { id: number; name: string };

export type Overview = {
  reporting_month: string;
  organization_name: string;
  team: Team | null;
  eligible_employees: number;
  respondents: number;
  participation_percent: number | null;
  average_score: number | null;
  average_withheld: boolean;
  minimum_respondents: number;
};

/** What the employee has answered so far; null means not answered yet. */
export type Answers = { connected: number | null; supported: number | null; workload: number | null };
export type CompleteAnswers = { [K in keyof Answers]: number };
