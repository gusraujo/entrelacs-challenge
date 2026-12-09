import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { useNavigate } from "react-router";

import type { Answers, Checkin, CompleteAnswers } from "../domain/types";
import { QUESTIONS } from "../domain/questions";
import { ApiError, api } from "../services/api";
import { Alert, formatDate } from "./ui";

const SCALE = Array.from({ length: 11 }, (_, n) => n);

function errorMessage(error: Error): string {
  if (error instanceof ApiError) {
    if (error.isNetwork) return "Could not reach the server. Your answers are still here, so you can try again.";
    if (error.status === 422) return "Some answers were not accepted. Each answer must be a whole number from 0 to 10.";
    return `${error.message}. Your answers are still here, so you can try again.`;
  }
  return "Something went wrong. Your answers are still here, so you can try again.";
}

function ScaleQuestion({
  index,
  name,
  text,
  value,
  invalid,
  onChange,
}: {
  index: number;
  name: keyof Answers;
  text: string;
  value: number | null;
  invalid: boolean;
  onChange: (value: number) => void;
}) {
  const hintId = `${name}-hint`;
  const errorId = `${name}-error`;
  return (
    <fieldset
      role="radiogroup"
      aria-required="true"
      aria-invalid={invalid || undefined}
      aria-describedby={invalid ? `${hintId} ${errorId}` : hintId}
      className="space-y-3"
    >
      <legend className="font-medium">
        {index + 1}. {text}
      </legend>
      <p id={hintId} className="text-sm text-slate-600">
        0 means not at all, 10 means completely.
      </p>
      <div className="grid grid-cols-6 gap-2 sm:grid-cols-11">
        {SCALE.map((n) => (
          <label key={n} className="block">
            <input
              type="radio"
              name={name}
              value={n}
              checked={value === n}
              onChange={() => onChange(n)}
              className="peer sr-only"
            />
            <span className="flex h-11 cursor-pointer items-center justify-center rounded-lg border border-slate-300 bg-white font-medium text-slate-800 select-none hover:border-teal-600 peer-checked:border-teal-700 peer-checked:bg-teal-700 peer-checked:text-white peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-teal-700">
              {n}
            </span>
          </label>
        ))}
      </div>
      {invalid && (
        <p id={errorId} className="text-sm font-medium text-red-700">
          Choose a value from 0 to 10 to answer this question.
        </p>
      )}
    </fieldset>
  );
}

export function CheckinForm({ draft }: { draft: Checkin }) {
  const queryClient = useQueryClient();
  const navigate = useNavigate();
  const fromDraft: Answers = { connected: draft.connected, supported: draft.supported, workload: draft.workload };
  const [answers, setAnswers] = useState<Answers>(fromDraft);
  const [saved, setSaved] = useState<Answers>(fromDraft);
  const [savedAt, setSavedAt] = useState(draft.updated_at);
  const [showMissing, setShowMissing] = useState(false);
  const submitting = useRef(false);
  const formRef = useRef<HTMLFormElement>(null);

  const dirty = QUESTIONS.some((q) => answers[q.key] !== saved[q.key]);
  const missing = QUESTIONS.filter((q) => answers[q.key] === null);

  const save = useMutation({
    mutationFn: (values: Answers) => api.saveDraft(draft.id, values),
    onSuccess: (checkin, values) => {
      setSaved(values);
      setSavedAt(checkin.updated_at);
    },
  });

  const submit = useMutation({
    mutationFn: (values: CompleteAnswers) => api.submit(draft.id, values),
    onSuccess: (checkin) => {
      queryClient.setQueryData(["checkin", checkin.id], checkin);
      navigate(`/checkins/${checkin.id}`, { state: { justSubmitted: true } });
      void queryClient.invalidateQueries({ queryKey: ["checkins"] });
    },
    onError: (error) => {
      // Already submitted elsewhere (another tab, a retried request): show the stored result.
      if (error instanceof ApiError && error.status === 409) {
        navigate(`/checkins/${draft.id}`);
        void queryClient.invalidateQueries({ queryKey: ["checkins"] });
      }
    },
    onSettled: () => {
      submitting.current = false;
    },
  });

  useEffect(() => {
    if (!dirty) return;
    const warn = (event: BeforeUnloadEvent) => event.preventDefault();
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty]);

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    if (submitting.current) return;
    if (missing.length > 0) {
      setShowMissing(true);
      formRef.current?.querySelector<HTMLInputElement>(`input[name="${missing[0]!.key}"]`)?.focus();
      return;
    }
    submitting.current = true;
    save.reset();
    submit.mutate(answers as CompleteAnswers);
  }

  const busy = save.isPending || submit.isPending;
  const error = submit.error ?? save.error;

  return (
    <form ref={formRef} onSubmit={onSubmit} noValidate className="space-y-8">
      <div>
        <h2 className="text-lg font-semibold">Your check-in</h2>
        <p className="text-sm text-slate-600">
          Answer all three questions to submit. You can save and come back later; submitted check-ins cannot be changed.
        </p>
      </div>

      <fieldset disabled={submit.isPending} className="space-y-8">
        {QUESTIONS.map((q, i) => (
          <ScaleQuestion
            key={q.key}
            index={i}
            name={q.key}
            text={q.text}
            value={answers[q.key]}
            invalid={showMissing && answers[q.key] === null}
            onChange={(value) => setAnswers((prev) => ({ ...prev, [q.key]: value }))}
          />
        ))}
      </fieldset>

      <div aria-live="polite" className="space-y-3">
        {showMissing && missing.length > 0 && (
          <Alert>
            {missing.length === 1 ? "One question is" : `${missing.length} questions are`} still unanswered.
          </Alert>
        )}
        {error && !(error instanceof ApiError && error.status === 409) && <Alert>{errorMessage(error)}</Alert>}
        {save.isSuccess && !dirty && <Alert tone="success">Progress saved.</Alert>}
      </div>

      <div className="flex flex-col-reverse gap-3 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-slate-600">
          {dirty ? "You have unsaved changes." : `Last saved ${formatDate(savedAt)}`}
        </p>
        <div className="flex flex-col gap-3 sm:flex-row">
          <button
            type="button"
            className="btn-secondary px-4 py-2"
            disabled={busy || !dirty}
            onClick={() => save.mutate(answers)}
          >
            {save.isPending ? "Saving…" : "Save progress"}
          </button>
          <button type="submit" className="btn-primary" disabled={busy}>
            {submit.isPending ? "Submitting…" : "Submit check-in"}
          </button>
        </div>
      </div>
    </form>
  );
}
