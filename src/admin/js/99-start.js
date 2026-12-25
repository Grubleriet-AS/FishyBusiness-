// the refresh every minute; admin_trend and admin_players again on the tabs that show them (Status, and the accounts on Nøkkeltall and Mediekort: Codex
// on #1013), also after a failed answer. Named so admintest can call it without waiting a minute (not «refresh»: 00-grunn.js renews the sign-in with that)
function oppfrisk(){ if (DATA && (DEMO || SES) && TAB !== 'tilbake' && TAB !== 'agent' && TAB !== 'discord') { DATA = null; if (TAB === 'status' || TAB === 'oversikt' || TAB === 'mediekort'){ TRD = -1; SPLD = -1; } load(); } }
ruteLes(); render(); setInterval(oppfrisk, 60000);
