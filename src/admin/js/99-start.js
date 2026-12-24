ruteLes(); render(); setInterval(() => { if (DATA && (DEMO || SES) && TAB !== 'tilbake' && TAB !== 'agent' && TAB !== 'discord') { DATA = null; if (TAB === 'status'){ TRD = -1; } load(); } }, 60000);
