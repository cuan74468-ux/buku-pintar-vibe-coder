/** Container-bound Google Apps Script. Install only in the private curatorial register.
 * This menu creates a PRIVATE local JSON snapshot for review; no publication, web app, token or external request.
 * Never paste secrets or private links into public metadata fields.
 */
function onOpen() {
  SpreadsheetApp.getUi().createMenu('Pustaka Digital').addItem('Ekspor data untuk pemeriksaan', 'exportLibraryPreview').addToUi();
}
function exportLibraryPreview() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const tabs = ['koleksi','aset','edisi'];
  const result = {};
  tabs.forEach(function(name) {
    const sheet = ss.getSheetByName(name);
    if (!sheet) throw new Error('Tab belum tersedia: '+name);
    result[name] = sheet.getDataRange().getDisplayValues();
  });
  const blob = Utilities.newBlob(JSON.stringify(result,null,2),'application/json','pustaka-preview-'+Utilities.formatDate(new Date(),'Asia/Jakarta','yyyyMMdd-HHmmss')+'.json');
  const file = DriveApp.createFile(blob);
  file.setSharing(DriveApp.Access.PRIVATE,DriveApp.Permission.NONE);
  SpreadsheetApp.getUi().alert('Snapshot privat dibuat di My Drive. Jangan unggah snapshot mentah ke GitHub. Gunakan proses review ekspor. File: '+file.getName());
}
