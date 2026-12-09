import type { Answers } from "./types";

export const QUESTIONS: { key: keyof Answers; text: string }[] = [
  { key: "connected", text: "How connected do you feel to the people around you?" },
  { key: "supported", text: "How supported do you feel at work?" },
  { key: "workload", text: "How manageable does your workload feel?" },
];
