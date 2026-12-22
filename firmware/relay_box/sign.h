// sign.h : HMAC-SHA-256. Every radio message and every QR code carries a signature, so only somebody who has the key can make one.
// Plain C++ with no library behind it, so what is tested on a PC is what runs in the boards.
#pragma once
#include <stdint.h>
#include <string.h>

class Sha256 {
public:
  Sha256() { static const uint32_t start[8] = {0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19}; memcpy(h, start, sizeof h); }
  void add(const void *data, unsigned len) { const uint8_t *p = (const uint8_t *)data; while (len--) { b[n++ & 63] = *p++; if (!(n & 63)) block(); } }
  void end(uint8_t out[32]) {
    uint32_t bits = n * 8; uint8_t one = 0x80, zero = 0; add(&one, 1); while ((n & 63) != 56) add(&zero, 1);
    uint8_t len[8] = {0, 0, 0, 0, (uint8_t)(bits >> 24), (uint8_t)(bits >> 16), (uint8_t)(bits >> 8), (uint8_t)bits}; add(len, 8);
    for (int i = 0; i < 32; i++) out[i] = (uint8_t)(h[i / 4] >> (24 - 8 * (i & 3)));
  }
private:
  uint32_t h[8], n = 0; uint8_t b[64];
  static uint32_t rot(uint32_t x, int k) { return x >> k | x << (32 - k); }
  void block() {
    static const uint32_t K[64] = {
      0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
      0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da, 0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
      0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
      0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2};
    uint32_t w[16], a[8]; for (int i = 0; i < 16; i++) w[i] = (uint32_t)b[4*i] << 24 | (uint32_t)b[4*i+1] << 16 | (uint32_t)b[4*i+2] << 8 | b[4*i+3]; memcpy(a, h, sizeof a);
    for (int i = 0; i < 64; i++) {
      if (i > 15) { uint32_t x = w[(i-15) & 15], y = w[(i-2) & 15]; w[i & 15] += (rot(x, 7) ^ rot(x, 18) ^ x >> 3) + w[(i-7) & 15] + (rot(y, 17) ^ rot(y, 19) ^ y >> 10); }
      uint32_t t = a[7] + (rot(a[4], 6) ^ rot(a[4], 11) ^ rot(a[4], 25)) + ((a[4] & a[5]) ^ (~a[4] & a[6])) + K[i] + w[i & 15], u = (rot(a[0], 2) ^ rot(a[0], 13) ^ rot(a[0], 22)) + ((a[0] & a[1]) ^ (a[0] & a[2]) ^ (a[1] & a[2]));
      memmove(a + 1, a, 28); a[4] += t; a[0] = t + u;
    }
    for (int i = 0; i < 8; i++) h[i] += a[i];
  }
};

class Signer {
public:
  // 'use' keeps the signatures for the radio and for the pictures apart, although both come from the one key in config.h
  void key(const char *secret, const char *use) {
    uint8_t k[64] = {0}, x[64]; Sha256 s; s.add(secret, strlen(secret)); s.add("|", 1); s.add(use, strlen(use)); s.end(k);
    for (int i = 0; i < 64; i++) x[i] = k[i] ^ 0x36; inner = Sha256(); inner.add(x, 64); for (int i = 0; i < 64; i++) x[i] = k[i] ^ 0x5c; outer = Sha256(); outer.add(x, 64);
  }
  void sign(const void *p, unsigned n, uint8_t *tag, unsigned len) const { uint8_t d[32]; Sha256 a = inner, b = outer; a.add(p, n); a.end(d); b.add(d, 32); b.end(d); memcpy(tag, d, len); }
  bool good(const void *p, unsigned n, const uint8_t *tag, unsigned len) const { uint8_t d[32], x = 0; sign(p, n, d, 32); for (unsigned i = 0; i < len; i++) x |= d[i] ^ tag[i]; return x == 0; }   // takes the same time whether it matches or not
private:
  Sha256 inner, outer;
};
