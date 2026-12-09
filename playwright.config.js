import { defineConfig } from "@playwright/test";
import os from "node:os";
import path from "node:path";

const port = 5055;
const python = process.env.PYTHON ?? "python";

export default defineConfig({
  testDir: "tests/e2e",
  workers: 1,
  timeout: 30_000,
  use: { baseURL: `http://127.0.0.1:${port}`, viewport: { width: 1400, height: 900 } },
  webServer: {
    command: `"${python}" run.py`,
    url: `http://127.0.0.1:${port}/api/progress`,
    reuseExistingServer: false,
    env: {
      LAB_PORT: String(port),
      LAB_SYSTEMS_DIR: "solutions",
      LAB_DB: path.join(os.tmpdir(), `copilot-lab-e2e-${Date.now()}.sqlite3`),
    },
  },
});
