// the real box program and simulated vises behind the real phone page, in real time, on port 8123
#include "world.h"
#include "../drive/box_json.h"
#define PROGMEM
#include "../relay_box/page.h"
#include <sys/socket.h>
#include <netinet/in.h>
#include <fcntl.h>
#include <unistd.h>
#include <poll.h>
#include <chrono>
int main() {
  srand(3); World w; Rig *a = w.add(VISE1), *b = w.add(VISE2), *g = w.add(GRIPPER); w.start(); a->j.th = b->j.th = -1.25; g->j.th = -5; g->j.L.contact = 50; int8_t sig[UNITS] = {0, -58, -71, -83}; w.in.manual = true;
  int s = socket(AF_INET, SOCK_STREAM, 0), one = 1; setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one); sockaddr_in q = {}; q.sin_family = AF_INET; q.sin_port = htons(8123); q.sin_addr.s_addr = htonl(INADDR_LOOPBACK); if (bind(s, (sockaddr*)&q, sizeof q)) return 1; listen(s, 16); auto t0 = std::chrono::steady_clock::now(); static char js[6000], rq[4096];
  for (;;) {
    uint64_t real = std::chrono::duration_cast<std::chrono::microseconds>(std::chrono::steady_clock::now()-t0).count(); if (real > 400ull*1000000) return 0; while (T_us < real) w.step(); pollfd p = {s, POLLIN, 0}; if (poll(&p, 1, 3) <= 0) continue;
    int c = accept(s, 0, 0); int n = read(c, rq, sizeof rq-1); if (n <= 0) { close(c); continue; } rq[n] = 0; uint32_t now = w.ms(); std::string body, type = "text/plain"; float u = 0, x = 0, v = 0;
    if (strstr(rq, "GET /api")) { w.box.pageSeen = now; boxJson(w.box, sig, w.in.manual, true, js, sizeof js, now); body = js; type = "application/json"; }
    else if (sscanf(rq, "POST /do?u=%f&a=%f", &u, &x) == 2) { const char *no = w.box.request((int)u, (int)x, now); body = no ? no : ""; } else if (sscanf(rq, "POST /set?u=%f&k=%f&v=%f", &u, &x, &v) == 3) { const char *no = w.box.change((int)u, (int)x, v, now); body = no ? no : "Saved."; }
    else if (strstr(rq, "POST /stop")) { w.box.cancel(now); body = "Stopped."; } else if (strstr(rq, "GET /manual0")) w.in.manual = false; else if (strstr(rq, "GET /manual1")) w.in.manual = true; else { body = PAGE; type = "text/html"; }
    std::string h = "HTTP/1.1 200 OK\r\nContent-Type: "+type+"\r\nContent-Length: "+std::to_string(body.size())+"\r\nConnection: close\r\n\r\n"+body; if (write(c, h.data(), h.size()) < 0) {} close(c);
  }
}
