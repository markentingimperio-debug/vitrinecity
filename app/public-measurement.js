import { measurementPage } from './public/measurement-policy.js';

// Older profile pages contain this exact standalone snippet for the same stream.
const legacyGoogleTag = /<!-- Google tag \(gtag\.js\) -->\s*<script async src="https:\/\/www\.googletagmanager\.com\/gtag\/js\?id=G-371KXJCRWH"><\/script>\s*<script>\s*window\.dataLayer = window\.dataLayer \|\| \[\];\s*function gtag\(\)\{dataLayer\.push\(arguments\);\}\s*gtag\('js', new Date\(\)\);\s*gtag\('config', 'G-371KXJCRWH'\);\s*<\/script>\s*/g;

export function injectPublicMeasurement(html, pathname) {
  if (!measurementPage(pathname) || typeof html !== 'string' || !/<\/body>/i.test(html)) return html;
  const tag = '<script src="/analytics.js?v=20261228-2" data-vc-google-analytics="enabled" defer></script>';
  const existing = /<script\b[^>]*\bsrc\s*=\s*["']\/analytics\.js(?:\?[^"']*)?["'][^>]*>\s*<\/script>/ig;
  // Replace prior first-party loader rather than double-counting page views.
  let seen = false;
  const page = html.replace(legacyGoogleTag, '').replace(existing, () => { if (seen) return ''; seen = true; return tag; });
  return seen ? page : page.replace(/<\/body>/i, tag + '</body>');
}
