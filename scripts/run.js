#!/usr/bin/env node
/*
 * Small launcher so `npm run dev` starts the Flask app directly instead of
 * the old Vite scaffold. It prefers the project's virtualenv when present.
 */
const { spawn } = require("child_process");
const fs = require("fs");
const path = require("path");

const root = path.resolve(__dirname, "..");
const venvPython =
  process.platform === "win32"
    ? path.join(root, "venv", "Scripts", "python.exe")
    : path.join(root, "venv", "bin", "python");

const python = process.env.PYTHON || (fs.existsSync(venvPython) ? venvPython : "python3");

const child = spawn(python, ["app.py"], {
  cwd: root,
  env: process.env,
  stdio: "inherit",
});

child.on("error", (error) => {
  console.error(`Could not start Python (${python}): ${error.message}`);
  console.error("Create/activate the virtualenv and install requirements.txt first.");
  process.exit(1);
});

child.on("exit", (code, signal) => {
  if (signal) {
    process.kill(process.pid, signal);
  } else {
    process.exit(code ?? 0);
  }
});
