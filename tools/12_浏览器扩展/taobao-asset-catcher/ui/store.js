/**
 * IndexedDB：持久化目录 handle（可结构化克隆）。
 * 注意：queryPermission 可自动查；requestPermission 必须在用户手势调用栈中触发。
 */
const DB_NAME = 'ats_catch';
const STORE = 'handles';

function openDB() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, 1);
    req.onupgradeneeded = () => req.result.createObjectStore(STORE);
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

export async function saveRootHandle(handle) {
  const db = await openDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, 'readwrite');
    tx.objectStore(STORE).put(handle, 'ats-root');
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

export async function getRootHandle() {
  const db = await openDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, 'readonly');
    const req = tx.objectStore(STORE).get('ats-root');
    req.onsuccess = () => resolve(req.result || null);
    req.onerror = () => reject(req.error);
  });
}

export async function checkPermission(handle) {
  if (!handle) return 'prompt';
  const opts = { mode: 'readwrite' };
  const q = await handle.queryPermission?.(opts);
  if (q === 'granted') return 'granted';
  return q || 'prompt';
}

export async function requestPermission(handle) {
  // 调用方必须在 click handler 的同步栈中调用本函数
  return await handle.requestPermission({ mode: 'readwrite' });
}
