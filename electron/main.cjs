
const { app, BrowserWindow } = require("electron");
const { spawn } = require("child_process");
const path = require("path");
const http = require("http");

let mainWindow;
let backendProcess;
let frontendProcess;

const isPackaged = app.isPackaged;
const projectPath = path.join(__dirname, "..");

function waitForServer(url, attempts = 90) {
  return new Promise((resolve, reject) => {
    let count = 0;

    function check() {
      const request = http.get(url, (response) => {
        response.resume();
        resolve();
      });

      request.on("error", () => {
        count++;

        if (count >= attempts) {
          reject(new Error(`Server did not start: ${url}`));
        } else {
          setTimeout(check, 1000);
        }
      });

      request.setTimeout(2000, () => request.destroy());
    }

    check();
  });
}

function startBackend() {
  let executable;
  let workingDirectory;

  if (isPackaged) {
    workingDirectory = path.join(
      process.resourcesPath,
      "backend",
      "JARVISBackend"
    );

    executable = path.join(
      workingDirectory,
      "JARVISBackend.exe"
    );

    backendProcess = spawn(executable, [], {
      cwd: workingDirectory,
      windowsHide: true
    });
  } else {
    executable = path.join(
      projectPath,
      "backend",
      "venv",
      "Scripts",
      "python.exe"
    );

    backendProcess = spawn(
      executable,
      [
        "-m",
        "uvicorn",
        "backend.api:app",
        "--host",
        "127.0.0.1",
        "--port",
        "8000"
      ],
      {
        cwd: projectPath,
        windowsHide: true
      }
    );
  }

  backendProcess.on("error", (error) => {
    console.error("Backend error:", error);
  });

  backendProcess.on("exit", (code) => {
    console.log("Backend exited:", code);
  });
}

function startDevelopmentFrontend() {
  frontendProcess = spawn(
    "npm.cmd",
    ["run", "dev", "--", "--host", "127.0.0.1"],
    {
      cwd: projectPath,
      shell: true,
      windowsHide: true
    }
  );

  frontendProcess.on("error", console.error);
}

async function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1450,
    height: 920,
    minWidth: 1050,
    minHeight: 700,
    backgroundColor: "#090a10",
    title: "JARVIS AI Studio",
    autoHideMenuBar: true,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true
    }
  });

  try {
    await waitForServer("http://127.0.0.1:8000/");

    if (isPackaged) {
      await mainWindow.loadFile(
        path.join(app.getAppPath(), "dist", "index.html")
      );
    } else {
      await waitForServer("http://127.0.0.1:5173/");
      await mainWindow.loadURL("http://127.0.0.1:5173/");
    }
  } catch (error) {
    console.error("Startup failed:", error);
  }
}

app.whenReady().then(async () => {
  startBackend();

  if (!isPackaged) {
    startDevelopmentFrontend();
  }

  await createWindow();
});

function stopServers() {
  if (backendProcess && !backendProcess.killed) {
    backendProcess.kill();
  }

  if (frontendProcess && !frontendProcess.killed) {
    frontendProcess.kill();
  }
}

app.on("window-all-closed", () => {
  stopServers();

  if (process.platform !== "darwin") {
    app.quit();
  }
});

app.on("before-quit", stopServers);

