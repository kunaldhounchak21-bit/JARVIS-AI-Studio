
const { app, BrowserWindow } = require("electron");
const { spawn } = require("child_process");
const path = require("path");
const http = require("http");

let mainWindow;
let backendProcess;
let frontendProcess;

const projectPath = path.join(__dirname, "..");

function waitForServer(url, attempts = 90) {
  return new Promise((resolve, reject) => {
    let count = 0;

    const check = () => {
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
    };

    check();
  });
}

function startBackend() {
  let python;
  let args;
  let cwd;

  if (app.isPackaged) {
    // Installed application
    const backendFolder = path.join(
      process.resourcesPath,
      "backend",
      "JARVISBackend"
    );

    python = path.join(
      backendFolder,
      "JARVISBackend.exe"
    );

    args = [
      "--host",
      "127.0.0.1",
      "--port",
      "8000"
    ];

    cwd = backendFolder;

  } else {
    // Development application
    python = path.join(
      projectPath,
      "backend",
      "venv",
      "Scripts",
      "python.exe"
    );

    args = [
      "-m",
      "uvicorn",
      "backend.api:app",
      "--host",
      "127.0.0.1",
      "--port",
      "8000"
    ];

    cwd = projectPath;
  }

  backendProcess = spawn(python, args, {
    cwd,
    windowsHide: true,
    stdio: "ignore"
  });

  backendProcess.on("error", (error) => {
    console.error("Backend error:", error);
  });

  backendProcess.on("exit", (code) => {
    console.log("Backend exited:", code);
  });
}

function startFrontend() {
  if (app.isPackaged) {
    return;
  }

  frontendProcess = spawn(
    "npm.cmd",
    ["run", "dev", "--", "--host", "127.0.0.1"],
    {
      cwd: projectPath,
      shell: true,
      windowsHide: true,
      stdio: "ignore"
    }
  );

  frontendProcess.on("error", (error) => {
    console.error("Frontend error:", error);
  });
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

    if (app.isPackaged) {
      await mainWindow.loadFile(
        path.join(projectPath, "dist", "index.html")
      );
    } else {
      await waitForServer("http://127.0.0.1:5173/");
      await mainWindow.loadURL("http://127.0.0.1:5173/");
    }

  } catch (error) {
    console.error("Application startup error:", error);

    mainWindow.loadURL(
      "data:text/html;charset=utf-8," +
      encodeURIComponent(`
        <html>
          <body style="background:#090a10;color:white;font-family:Arial;padding:40px">
            <h2>JARVIS AI Studio could not start</h2>
            <p>${error.message}</p>
            <p>Please restart the application.</p>
          </body>
        </html>
      `)
    );
  }
}

function stopServers() {
  if (backendProcess && !backendProcess.killed) {
    backendProcess.kill();
  }

  if (frontendProcess && !frontendProcess.killed) {
    frontendProcess.kill();
  }
}

app.whenReady().then(async () => {
  startBackend();
  startFrontend();

  await createWindow();
});

app.on("window-all-closed", () => {
  stopServers();

  if (process.platform !== "darwin") {
    app.quit();
  }
});

app.on("before-quit", stopServers);

app.on("activate", () => {
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow();
  }
});
