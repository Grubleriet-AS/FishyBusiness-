render(); setInterval(() => { if (DATA && (DEMO || SES) && TAB !== 'tilbake' && TAB !== 'agent') { DATA = null; if (TAB === 'status'){ TRD = -1; } load(); } }, 60000);
