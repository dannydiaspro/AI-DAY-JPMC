/* Visit schedule shared by every page.
   agenda.json holds: firstDate (YYYY-MM-DD), repeatWeeks (0 = one visit only),
   changes: [{ date: original YYYY-MM-DD, moveTo: new YYYY-MM-DD or "" to cancel }].
   Pages call AIDaySchedule.upcoming(agenda) to get the next visits. */
(function (root) {
  'use strict';
  function parse(s) { var p = (s || '').split('-'); if (p.length !== 3) return null; var d = new Date(+p[0], +p[1] - 1, +p[2]); return isNaN(d) ? null : d; }
  function iso(d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
  function addDays(d, n) { var x = new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); return x; }
  function mins(t) { var p = (t || '17:00').split(':'); return (+p[0]) * 60 + (+p[1] || 0); }

  // All visits (original series with moves/cancellations applied), sorted, as objects.
  function all(a, howMany) {
    a = a || {};
    var first = parse(a.firstDate || a.date);
    if (!first) return [];
    var step = Math.max(0, +a.repeatWeeks || 0) * 7;
    var change = {};
    (a.changes || []).forEach(function (c) { if (c && c.date) change[c.date] = c.moveTo || ''; });
    var out = [], n = step ? (howMany || 60) : 1;
    for (var k = 0; k < n; k++) {
      var orig = iso(addDays(first, k * step));
      if (orig in change) {
        if (!change[orig]) { out.push({ date: null, original: orig, cancelled: true }); continue; }
        out.push({ date: change[orig], original: orig, moved: change[orig] !== orig });
      } else out.push({ date: orig, original: orig });
    }
    return out.sort(function (x, y) { return (x.date || x.original).localeCompare(y.date || y.original); });
  }
  // Next visits that have not finished yet (a visit counts until the Clinic ends that day).
  function upcoming(a, count, now) {
    now = now || new Date();
    var today = iso(now), endM = mins(a && a.clinic && a.clinic.end);
    var nowM = now.getHours() * 60 + now.getMinutes();
    return all(a).filter(function (v) {
      if (!v.date) return false;
      return v.date > today || (v.date === today && nowM < endM);
    }).slice(0, count || 6);
  }
  function long(s) { var d = parse(s); return d ? d.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' }) : ''; }
  function short(s) { var d = parse(s); return d ? d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }) : ''; }
  function time(t) { if (!t) return ''; var p = t.split(':'); var h = +p[0]; return ((h % 12) || 12) + ':' + (p[1] || '00'); }
  function ampm(t) { if (!t) return ''; return (+t.split(':')[0] >= 12) ? 'PM' : 'AM'; }
  // What visitors can book right now (real time of day).
  function state(a, now) {
    now = now || new Date();
    a = a || {};
    var next = upcoming(a, 6, now), nd = next[0] && next[0].date;
    var isToday = !!nd && nd === iso(now), nowM = now.getHours() * 60 + now.getMinutes();
    var p = a.pulse || {}, c = a.clinic || {}, len = Math.max(5, +c.slotMinutes || 20);
    var cs = mins(c.start || '15:00'), ce = mins(c.end || '17:00');
    var lastStart = cs + Math.max(0, Math.floor((ce - cs) / len) - 1) * len;
    return {
      next: next, date: nd, isToday: isToday, nowM: nowM, slotLen: len,
      noDates: !nd,
      // the agenda content was published for a different (earlier) visit
      stale: !!nd && !!a.contentFor && a.contentFor !== nd,
      pulseClosed: !nd || (isToday && nowM >= mins(p.start || '13:00')),
      clinicClosed: !nd || (isToday && nowM >= lastStart),
      slotClosed: function (startM) { return !nd || (isToday && nowM >= startM); }
    };
  }
  root.AIDaySchedule = { state: state, mins: mins, all: all, upcoming: upcoming, long: long, short: short, time: time, ampm: ampm, iso: iso, parse: parse, addDays: addDays };
})(this);
