// Google Apps Script receiver for MD-CMS page-view logging
// (`log-url:` in config.yml). Appends each POSTed JSON record as one row
// to the sheet "pageviews" in the spreadsheet that holds this script.
// Same rules as tools/log_receiver.py: records of 4 KB or less, each field
// cut to 500 characters. Apps Script never sees the reader's IP address.
//
// Install: in the spreadsheet, Extensions > Apps Script, paste this file,
// then Deploy > New deployment > Web app (Execute as: Me, Who has access:
// Anyone). Use the web app URL (it ends in /exec) as log-url.
//
// Apps Script cannot set an HTTP status code, so the reply text says what
// happened: "ok", "too large", "bad json" or "no page".

var FIELDS = ['time', 'site', 'page', 'folder', 'section', 'category', 'session'];
var MAX_BODY = 4096;
var SHEET_NAME = 'pageviews';

function doPost(e) {
  var body = e && e.postData ? e.postData.contents : '';
  if (!body || body.length > MAX_BODY) return reply_('too large');

  var rec;
  try {
    rec = JSON.parse(body);
  } catch (err) {
    return reply_('bad json');
  }
  if (!rec || typeof rec !== 'object' || Array.isArray(rec) || !rec.page) {
    return reply_('no page');
  }

  // The leading apostrophe stores every value as plain text: Sheets then
  // never turns a value into a formula or a date.
  var row = FIELDS.map(function (k) {
    var v = rec[k] === undefined || rec[k] === null ? '' : String(rec[k]);
    return v ? "'" + v.slice(0, 500) : '';
  });

  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var book = SpreadsheetApp.getActiveSpreadsheet();
    var sheet = book.getSheetByName(SHEET_NAME) || book.insertSheet(SHEET_NAME);
    if (sheet.getLastRow() === 0) sheet.appendRow(FIELDS);
    sheet.appendRow(row);
  } finally {
    lock.releaseLock();
  }
  return reply_('ok');
}

function reply_(text) {
  return ContentService.createTextOutput(text).setMimeType(ContentService.MimeType.TEXT);
}
