// netlify/functions/data.js
// Proxies GET requests to Google Apps Script, bypassing CORS restrictions.
// The browser calls /.netlify/functions/data?league=X&division=Y
// This function calls Apps Script server-side and returns the result.

const APPS_SCRIPT_URL = 'https://script.google.com/a/macros/gotenzo.com/s/AKfycbzS6FcWrL6jYDxV3oWSJkb88nkb0mjrVWk2qoBtT0IODX2w86_SsjKTazzLAVdHKYXY/exec';

exports.handler = async (event) => {
  const { league = '', division = '' } = event.queryStringParameters || {};

  const url = new URL(APPS_SCRIPT_URL);
  if (league)   url.searchParams.set('league',   league);
  if (division) url.searchParams.set('division', division);

  try {
    const res  = await fetch(url.toString());
    const data = await res.json();

    return {
      statusCode: 200,
      headers: {
        'Content-Type':                'application/json',
        'Access-Control-Allow-Origin': '*',
      },
      body: JSON.stringify(data),
    };
  } catch (err) {
    return {
      statusCode: 500,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status: 'error', message: err.message }),
    };
  }
};
