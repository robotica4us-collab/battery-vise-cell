#pragma once
#include "WiFi.h"
typedef enum { HTTP_ANY, HTTP_GET, HTTP_POST } HTTPMethod;
struct WebServer { typedef std::function<void(void)> THandlerFunction; WebServer(int port = 80); void begin(); void handleClient(); void on(const char *uri, THandlerFunction fn); void on(const char *uri, HTTPMethod method, THandlerFunction fn); void send(int code, const char *type, const char *content); void send_P(int code, const char *type, const char *content); bool hasArg(const char *name); String arg(const char *name); };
