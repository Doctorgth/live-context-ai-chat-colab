import apiClient from '@/api/client.js';

export async function getDriveStatus() {
  const res = await apiClient.get('/drive/status');
  return res.data;
}

export async function connectDrive(driveRoot = null, migrateLocal = false) {
  const res = await apiClient.post('/drive/connect', {
    drive_root: driveRoot || null,
    migrate_local: migrateLocal
  });
  return res.data;
}

export async function disconnectDrive() {
  const res = await apiClient.post('/drive/disconnect');
  return res.data;
}
