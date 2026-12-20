// box_json.h : everything the phone page shows, as one small text
#pragma once
#include <stdarg.h>
#include "box.h"

class Text { char *b; int n, at; public: Text(char *buf, int size) : b(buf), n(size), at(0) { b[0] = 0; } int length() const { return at; }
  void add(const char *f, ...) { if (at >= n - 1) return; va_list a; va_start(a, f); int k = vsnprintf(b + at, n - at, f, a); va_end(a); at += k < 0 ? 0 : k; if (at > n - 1) at = n - 1; } };

inline int boxJson(const Box &x, const int8_t *signal, bool manual, bool relaysOk, char *buf, int size, uint32_t now) {
  Text t(buf, size); t.add("{\"manual\":%d,\"relays\":%d,\"doing\":[%d,%d],\"finish\":%d,\"fault\":\"%s\",\"who\":\"%s\",\"detail\":%d,\"haas\":[%d,%d,%d,%d],\"units\":[", manual, relaysOk, x.doingUnit(), x.doingAction(), x.out.mfin, faultText(x.fault), x.fault ? unitName(x.faultUnit) : "", x.faultDetail, x.inputs().go, x.inputs().zero, x.inputs().one, x.lastNumber);
  bool first = true;
  for (uint8_t u = 1; u < UNITS; u++) if (x.inUse & 1 << u) {
    const Box::Known &k = x.unit[u]; const Status &s = k.s;
    t.add("%s{\"u\":%d,\"name\":\"%s\",\"seen\":%d,\"lost\":%d,\"state\":%d,\"busy\":%d,\"nm\":%.2f,\"turns\":%.2f,\"volts\":%.1f,\"heat\":%d,\"signal\":%d,\"age\":%lu,\"low\":%d,\"learned\":%d,\"place\":%d,\"stuck\":%d,\"felt\":%d,\"cycles\":%lu,\"fault\":\"%s\",\"set\":[0", first ? "" : ",", u, unitName(u), k.seen, k.lost, s.state, (s.flags & T_BUSY) != 0, s.torque / 100.0, s.turns / 100.0, s.battery / 1000.0, s.heat, signal[u], (unsigned long)((now - k.at) / 1000), (s.flags & T_LOW) != 0, (s.flags & T_LEARNED) != 0, (s.flags & T_PLACE) != 0, (s.flags & T_SWITCH) != 0, (s.flags & T_FELT) != 0, (unsigned long)s.cycles, faultText(s.fault));
    for (int i = 1; i < KEYS; i++) if (k.has & 1 << i) t.add(",%.6g", k.set[i]); else t.add(",null"); t.add("]}"); first = false;
  }
  t.add("],\"log\":["); int n = x.logged < 24 ? x.logged : 24; static const char *kind[] = {"started", "done", "", "stopped"};
  for (int i = 0; i < n; i++) { const Box::Event &e = x.log[(x.logged - 1 - i + 240) % 24]; t.add("%s[%lu,\"%s\",\"%s\",\"%s\",%d]", i ? "," : "", (unsigned long)((now - e.at) / 1000), e.unit ? unitName(e.unit) : "Machine", e.unit ? actionName(e.action) : "signal", e.kind == 2 || e.kind == 3 && e.fault != F_STOPPED ? faultText(e.fault) : kind[e.kind], e.kind); }
  t.add("]}"); return t.length();
}
