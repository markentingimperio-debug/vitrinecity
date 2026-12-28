import { measurementContext } from './measurement-policy.js?v=20261228';
import { flushReceipts, clearPendingReceipts } from './measurement-receipts.js';

const existingStream = 'G-0V9KJQMH0V';
const siteStream = 'G-371KXJCRWH';
const context = measurementContext(location, document.referrer);

function measurementChoice() {
  try {
    const internal = localStorage.getItem('vc_analytics_consent');
    const google = localStorage.getItem('vc_google_analytics_consent_v1');
    if (internal === 'essential' || google === 'essential') return 'essential';
    return internal === 'accepted' && google === 'accepted' ? 'accepted' : 'unselected';
  } catch {
    return 'essential';
  }
}

const initialChoice = measurementChoice();
if (context && ['vitrinecity.com', 'www.vitrinecity.com'].includes(location.hostname) && initialChoice !== 'essential' && !window.__vcGoogleAnalyticsLoaded) {
  window.__vcGoogleAnalyticsLoaded = true;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  const gtag = window.gtag;
  let choice = initialChoice;
  let existingStreamStarted = false;
  const page = choice === 'accepted' ? context : {
    page_location: context.page_location.split('?')[0],
    page_referrer: '',
    page_title: context.page_title
  };

  // Start with analytics and advertising storage denied. The new stream receives
  // a limited signal before a choice; explicit opt-out stops both streams.
  gtag('consent', 'default', { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
  gtag('set', 'ads_data_redaction', true);
  gtag('set', 'url_passthrough', false);
  gtag('set', page);
  gtag('js', new Date());

  function pageView(stream, page) {
    gtag('config', stream, { ...page, send_page_view: false, allow_google_signals: false, allow_ad_personalization_signals: false });
    gtag('event', 'page_view', { ...page, send_to: stream });
  }

  function flush() {
    if (choice === 'accepted') void flushReceipts(gtag, context, existingStream);
  }

  function syncConsent() {
    choice = measurementChoice();
    window[`ga-disable-${siteStream}`] = choice === 'essential';
    window[`ga-disable-${existingStream}`] = choice !== 'accepted';
    gtag('consent', 'update', { analytics_storage: choice === 'accepted' ? 'granted' : 'denied' });
    if (choice !== 'accepted') {
      clearPendingReceipts();
      return;
    }
    if (!existingStreamStarted) {
      existingStreamStarted = true;
      pageView(existingStream, context);
    }
    flush();
  }

  syncConsent();
  pageView(siteStream, page);
  document.addEventListener('vc:measurement-consent', syncConsent);
  window.addEventListener('storage', syncConsent);
  document.addEventListener('vc:measurement-receipts', flush);

  const script = document.createElement('script');
  script.async = true;
  script.referrerPolicy = 'strict-origin';
  script.src = `https://www.googletagmanager.com/gtag/js?id=${siteStream}`;
  document.head.appendChild(script);
}
