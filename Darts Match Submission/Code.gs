// ============================================================
//  COLDA Match Submission — Google Apps Script
//  Paste this entire file into your Google Sheet's Apps Script
//  editor (Extensions → Apps Script), then deploy as a Web App.
// ============================================================

/**
 * Runs once to create column headers on row 1.
 * Run this manually from the editor before first use.
 */
function setupHeaders() {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
  sheet.getRange(1, 1, 1, 12).setValues([[
    'Submitted At',
    'League',
    'Division',
    'Venue',
    'Player 1', 'P1 Score', 'P1 180s',
    'Player 2', 'P2 Score', 'P2 180s',
    'High Checkouts',
    'Lowest Legs'
  ]]);
  sheet.getRange(1, 1, 1, 12).setFontWeight('bold');
  sheet.setFrozenRows(1);
}

/**
 * Receives POST requests from the submission form and
 * appends a new row to the active sheet.
 */
function doPost(e) {
  try {
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
    const data  = JSON.parse(e.postData.contents);

    const checkouts = (data.highCheckouts || [])
      .map(c => `${c.player}: ${c.score}`)
      .join('; ') || '—';

    const legs = (data.lowestLegs || [])
      .map(l => `${l.player}: ${l.darts} darts`)
      .join('; ') || '—';

    sheet.appendRow([
      new Date(data.submittedAt),          // Submitted At
      data.league,                          // League
      data.division,                        // Division
      data.venue,                           // Venue
      data.player1.name,                    // Player 1
      data.player1.score,                   // P1 Score
      data.player1._180s,                   // P1 180s
      data.player2.name,                    // Player 2
      data.player2.score,                   // P2 Score
      data.player2._180s,                   // P2 180s
      checkouts,                            // High Checkouts
      legs                                  // Lowest Legs
    ]);

    return buildResponse({ status: 'ok' });

  } catch (err) {
    return buildResponse({ status: 'error', message: err.message });
  }
}

/**
 * Handles GET requests from the League Results page.
 * Optional query params: ?league=Silver&division=Silver+I
 * Returns all matching rows as JSON.
 */
function doGet(e) {
  try {
    const sheet    = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
    const league   = (e.parameter.league   || '').trim();
    const division = (e.parameter.division || '').trim();

    const data = sheet.getDataRange().getValues();
    if (data.length <= 1) return buildResponse({ status: 'ok', results: [] });

    const rows = data.slice(1); // skip header row

    const results = rows
      .filter(row => {
        if (league   && row[1] !== league)   return false;
        if (division && row[2] !== division) return false;
        return true;
      })
      .map(row => ({
        submittedAt:   row[0] ? new Date(row[0]).toISOString() : '',
        league:        row[1],
        division:      row[2],
        venue:         row[3],
        player1:       { name: row[4], score: row[5], _180s: row[6] },
        player2:       { name: row[7], score: row[8], _180s: row[9] },
        highCheckouts: row[10] || '—',
        lowestLegs:    row[11] || '—',
      }))
      .reverse(); // most recent first

    return buildResponse({ status: 'ok', results });

  } catch (err) {
    return buildResponse({ status: 'error', message: err.message });
  }
}

function buildResponse(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
