const { app, BrowserWindow, dialog, shell } = require('electron');
const { spawn, execFileSync } = require('node:child_process');
const http = require('node:http');
const path = require('node:path');

let backendProcess = null;
let mainWindow = null;
let backendUrl = null;
let backendReady = false;
let quitting = false;

const instanceLock = app.requestSingleInstanceLock();
if (!instanceLock) {
  app.quit();
}

function backendExecutable() {
  if (app.isPackaged) {
    return path.join(process.resourcesPath, 'backend', 'NutriVision_Backend.exe');
  }
  return path.join(__dirname, '..', 'dist', 'NutriVision_Portable.exe');
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1440,
    height: 920,
    minWidth: 1080,
    minHeight: 700,
    show: false,
    autoHideMenuBar: true,
    backgroundColor: '#f7faf9',
    icon: path.join(__dirname, 'build', 'icon.ico'),
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      sandbox: true,
      webSecurity: true
    }
  });

  mainWindow.loadFile(path.join(__dirname, 'loading.html'));
  mainWindow.once('ready-to-show', () => mainWindow.show());

  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url);
    return { action: 'deny' };
  });
  mainWindow.webContents.on('will-navigate', (event, url) => {
    if (!backendUrl || !url.startsWith(backendUrl)) {
      event.preventDefault();
      shell.openExternal(url);
    }
  });
  mainWindow.webContents.session.setPermissionRequestHandler((_webContents, _permission, callback) => {
    callback(false);
  });
  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

function showStartupError(message) {
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.loadURL(`data:text/html;charset=utf-8,${encodeURIComponent(`
      <main style="font:16px Segoe UI,sans-serif;padding:48px;color:#172b2a">
        <h1>NutriVision could not start</h1><p>${message}</p>
      </main>
    `)}`);
  }
  dialog.showErrorBox('NutriVision AI', message);
}

function loadBackendWhenReady(url, attemptsRemaining = 120) {
  if (quitting || backendReady) return;
  const request = http.get(url, { timeout: 500 }, (response) => {
    response.resume();
    backendReady = true;
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.loadURL(url);
    }
  });
  request.on('timeout', () => request.destroy());
  request.on('error', () => {
    if (attemptsRemaining > 1) {
      setTimeout(() => loadBackendWhenReady(url, attemptsRemaining - 1), 250);
    }
  });
}

function startBackend() {
  const executable = backendExecutable();
  const runtimeDirectory = path.join(app.getPath('userData'), 'NutriVision_Data');
  const environment = {
    ...process.env,
    NUTRIVISION_NO_BROWSER: '1',
    NUTRIVISION_DATA_DIR: runtimeDirectory,
    PYTHONUNBUFFERED: '1'
  };

  backendProcess = spawn(executable, [], {
    env: environment,
    windowsHide: true,
    stdio: ['ignore', 'pipe', 'pipe']
  });

  let output = '';
  const readOutput = (chunk) => {
    const text = chunk.toString();
    output += text;
    const match = output.match(/Running at (http:\/\/127\.0\.0\.1:\d+)/);
    if (match && !backendUrl) {
      backendUrl = match[1];
      loadBackendWhenReady(backendUrl);
    }
  };

  backendProcess.stdout.on('data', readOutput);
  backendProcess.stderr.on('data', readOutput);
  backendProcess.on('error', (error) => {
    showStartupError(`Backend executable could not be launched. ${error.message}`);
  });
  backendProcess.on('exit', (code) => {
    backendProcess = null;
    if (!quitting && code !== 0) {
      showStartupError(`The local NutriVision service stopped unexpectedly (exit code ${code}).`);
    }
  });

  setTimeout(() => {
    if (!backendReady && !quitting) {
      showStartupError('The local NutriVision service did not become ready within 60 seconds.');
    }
  }, 60000);
}

function stopBackend() {
  if (!backendProcess || backendProcess.killed) return;
  try {
    execFileSync('taskkill.exe', ['/pid', String(backendProcess.pid), '/t', '/f'], {
      windowsHide: true,
      stdio: 'ignore'
    });
  } catch (_error) {
    backendProcess.kill();
  }
  backendProcess = null;
}

if (instanceLock) {
  app.whenReady().then(() => {
    createWindow();
    startBackend();
    if (process.argv.includes('--smoke-test')) {
      setTimeout(() => app.quit(), 20000);
    }
  });

  app.on('second-instance', () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });

  app.on('before-quit', () => {
    quitting = true;
    stopBackend();
  });

  app.on('window-all-closed', () => app.quit());
}
