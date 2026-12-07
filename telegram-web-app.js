/*
 * NEON//STACK - bridge local do Telegram WebApp.
 *
 * Objetivo: permitir que o mesmo index.html rode dentro do Telegram e em um
 * WebView Android puro (Capacitor) sem erros de console e sem depender de
 * rede quando não estiver no Telegram.
 *
 * - No Telegram: carrega o script oficial e avisa o jogo quando a API está pronta.
 * - Fora do Telegram: instala um stub seguro (no-op) da API.
 */
(function () {
  'use strict';

  function detectTelegram() {
    try {
      if (typeof window.TelegramWebviewProxy !== 'undefined') return true;
      if (typeof window.TelegramWebviewProxyProto !== 'undefined') return true;
      var haystack = String(window.location.hash || '') + String(window.location.search || '');
      if (/tgWebApp(Data|StartParam|Version|Platform|ThemeParams)/.test(haystack)) return true;
      if (/Telegram/i.test(navigator.userAgent || '')) return true;
      if (window.parent && window.parent !== window) {
        try {
          if (window.parent.TelegramWebviewProxy) return true;
        } catch (e) {
          /* cross-origin: ignora */
        }
      }
    } catch (e) {
      /* detecção nunca deve quebrar o jogo */
    }
    return false;
  }

  function makeStub() {
    if (window.Telegram && window.Telegram.WebApp) return;
    var noop = function () {};
    var openFallback = function (url) {
      try {
        if (url) window.open(url, '_blank', 'noopener');
      } catch (e) {
        /* noop */
      }
    };
    window.Telegram = window.Telegram || {};
    window.Telegram.WebApp = {
      initData: '',
      initDataUnsafe: {},
      version: '6.0',
      platform: 'web',
      colorScheme: 'dark',
      themeParams: {},
      isExpanded: true,
      viewportHeight: window.innerHeight,
      viewportStableHeight: window.innerHeight,
      ready: noop,
      expand: noop,
      close: noop,
      disableVerticalSwipes: noop,
      enableVerticalSwipes: noop,
      setHeaderColor: noop,
      setBackgroundColor: noop,
      setBottomBarColor: noop,
      onEvent: noop,
      offEvent: noop,
      sendData: noop,
      openLink: openFallback,
      openTelegramLink: openFallback,
      isVersionAtLeast: function () { return true; },
      HapticFeedback: {
        impactOccurred: noop,
        notificationOccurred: noop,
        selectionChanged: noop
      },
      BackButton: {
        isVisible: false,
        show: noop,
        hide: noop,
        onClick: noop,
        offClick: noop
      },
      MainButton: {
        isVisible: false,
        isActive: true,
        show: noop,
        hide: noop,
        setText: noop,
        onClick: noop,
        offClick: noop
      },
      CloudStorage: {
        getItem: function (_key, cb) { if (typeof cb === 'function') cb(null, null); },
        setItem: function (_key, _value, cb) { if (typeof cb === 'function') cb(null); },
        removeItem: function (_key, cb) { if (typeof cb === 'function') cb(null); }
      }
    };
  }

  var callbacks = [];
  var announced = false;

  function announce() {
    if (!window.NEON_TELEGRAM_READY) {
      window.NEON_TELEGRAM_READY = true;
    }
    try {
      window.dispatchEvent(new CustomEvent('neon:telegram-ready'));
    } catch (e) {
      /* navegadores antigos sem CustomEvent */
      try {
        var ev = document.createEvent('Event');
        ev.initEvent('neon:telegram-ready', true, true);
        window.dispatchEvent(ev);
      } catch (e2) {
        /* noop */
      }
    }
    announced = true;
    while (callbacks.length) {
      try {
        callbacks.shift()();
      } catch (e) {
        /* um callback não deve impedir os outros */
      }
    }
  }

  function settle() {
    announce();
  }

  var inTelegram = detectTelegram();

  window.NEON_TELEGRAM = {
    inTelegram: inTelegram,
    whenReady: function (cb) {
      if (typeof cb !== 'function') return;
      if (announced) {
        cb();
      } else {
        callbacks.push(cb);
      }
    }
  };

  if (!inTelegram) {
    makeStub();
    settle();
    return;
  }

  var script = document.createElement('script');
  script.src = 'https://telegram.org/js/telegram-web-app.js';
  script.async = true;
  script.onload = function () {
    if (!(window.Telegram && window.Telegram.WebApp)) makeStub();
    settle();
  };
  script.onerror = function () {
    makeStub();
    settle();
  };
  document.head.appendChild(script);

  /* Se a rede falhar silenciosamente, libera o jogo com o stub. */
  setTimeout(function () {
    if (!announced) {
      if (!(window.Telegram && window.Telegram.WebApp)) makeStub();
      settle();
    }
  }, 5000);
})();
