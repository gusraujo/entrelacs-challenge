import { defineConfig, devices } from "@playwright/test";

// Runs against the Docker Compose stack: start it first with `docker compose up -d --build`.
export default defineConfig({
  testDir: "e2e",
  use: {
    baseURL: "http://localhost:8080",
    trace: "retain-on-failure",
  },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"] } },
    { name: "mobile", use: { ...devices["Pixel 7"] } },
  ],
  workers: 1,
});
