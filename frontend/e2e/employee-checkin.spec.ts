import { expect, test, type Page } from "@playwright/test";

// Nina has no seeded check-ins. Her submissions land in the current month, so the
// fixed November HR report is never affected and the test can run repeatedly.
const EMPLOYEE = { email: "nina@lumen.example", password: "wellbeing-demo" };

function question(page: Page, topic: RegExp) {
  return page.getByRole("radiogroup", { name: topic });
}

async function answer(page: Page, topic: RegExp, value: number) {
  await question(page, topic).getByText(String(value), { exact: true }).click();
}

test("an employee saves a partial check-in, resumes it after a reload, and submits it", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Email").fill(EMPLOYEE.email);
  await page.getByLabel("Password").fill(EMPLOYEE.password);
  await page.getByRole("button", { name: "Sign in" }).click();

  const startButton = page.getByRole("button", { name: "Start a check-in" });
  const form = page.getByRole("heading", { name: "Your check-in" });
  await expect(startButton.or(form)).toBeVisible();
  if (await startButton.isVisible()) await startButton.click();
  await expect(form).toBeVisible();

  await answer(page, /connected/, 7);
  await answer(page, /supported/, 4);
  await page.getByRole("button", { name: "Save progress" }).click();
  await expect(page.getByText("Progress saved.")).toBeVisible();

  await page.reload();
  await expect(question(page, /connected/).getByRole("radio", { name: "7", exact: true })).toBeChecked();
  await expect(question(page, /supported/).getByRole("radio", { name: "4", exact: true })).toBeChecked();

  await page.getByRole("button", { name: "Submit check-in" }).click();
  await expect(page.getByText("One question is still unanswered.")).toBeVisible();

  await answer(page, /workload/, 10);
  await page.getByRole("button", { name: "Submit check-in" }).click();

  await expect(page.getByText("Check-in submitted. Thank you.")).toBeVisible();
  await expect(page.getByText("70.0", { exact: true })).toBeVisible();
  await expect(page.getByText("How manageable does your workload feel?")).toBeVisible();
  await expect(page.getByRole("button", { name: "Submit check-in" })).toHaveCount(0);
});
