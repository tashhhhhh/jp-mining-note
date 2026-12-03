// One short request decides whether card lookups can run.
// Desktop leaves this on. A phone stays off unless AnkiConnect answers,
// which is how Kioku exposes the desktop add-on. AnkiDroid does not.
var jpmnAnkiConnectProbe = null;

function jpmnProbeAnkiConnect(timeoutMs) {
  const limit = timeoutMs || 800;
  return new Promise((resolve) => {
    let settled = false;
    const finish = (ok) => {
      if (settled) {
        return;
      }
      settled = true;
      resolve(ok);
    };
    try {
      const xhr = new XMLHttpRequest();
      xhr.timeout = limit;
      xhr.addEventListener("error", () => finish(false));
      xhr.addEventListener("timeout", () => finish(false));
      xhr.addEventListener("load", () => {
        try {
          const response = JSON.parse(xhr.responseText);
          finish(!!response && response.error == null && Object.prototype.hasOwnProperty.call(response, "result"));
        } catch (e) {
          finish(false);
        }
      });
      xhr.open("POST", "http://127.0.0.1:8765");
      xhr.send(JSON.stringify({action: "version", version: 6}));
    } catch (e) {
      finish(false);
    }
  });
}

function jpmnAnkiConnectReady(configured) {
  if (configured) {
    return Promise.resolve(true);
  }
  if (jpmnAnkiConnectProbe === null) {
    jpmnAnkiConnectProbe = jpmnProbeAnkiConnect(800);
  }
  return jpmnAnkiConnectProbe;
}
