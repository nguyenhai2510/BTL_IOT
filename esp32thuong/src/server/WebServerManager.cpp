#include "WebServerManager.h"

#include "HtmlPage.h"

#include "../core/SharedData.h"
#include "../device/ServoDevice.h"

#include <WiFi.h>

// =========================
// WEB SERVER
// =========================

WebServer server(80);

// =========================
// ROOT PAGE
// =========================

void handleRoot()
{
    server.send(
        200,
        "text/html",
        htmlPage()
    );
}

// =========================
// SAVE CONFIG
// =========================

void handleSave()
{
    if (
        !server.hasArg("servo1") ||
        !server.hasArg("servo2")
    )
    {
        server.send(
            400,
            "text/plain",
            "Missing Params"
        );

        return;
    }

    String s1 =
        server.arg("servo1");

    String s2 =
        server.arg("servo2");

    s1.toLowerCase();

    s2.toLowerCase();

    if (s1 == s2)
    {
        server.send(
            400,
            "text/plain",
            "Duplicate Color"
        );

        return;
    }

    xSemaphoreTake(
        colorMutex,
        portMAX_DELAY
    );

    strncpy(
        servo1Color,
        s1.c_str(),
        sizeof(servo1Color)
    );

    strncpy(
        servo2Color,
        s2.c_str(),
        sizeof(servo2Color)
    );

    xSemaphoreGive(
        colorMutex
    );

    server.send(
        200,
        "text/plain",
        "Saved"
    );
}

// =========================
// RECEIVE COLOR
// =========================

void handleColor()
{
    if (!server.hasArg("value"))
    {
        server.send(
            400,
            "text/plain",
            "Missing Color"
        );

        return;
    }

    String color =
        server.arg("value");

    color.toLowerCase();

    ProductData data;

    memset(
        &data,
        0,
        sizeof(data)
    );

    strncpy(
        data.color,
        color.c_str(),
        sizeof(data.color) - 1
    );

    BaseType_t result =
        xQueueSend(
            productQueue,
            &data,
            0
        );

    if (result == pdTRUE)
    {
        Serial.print(
            "Queue Add: "
        );

        Serial.println(
            data.color
        );

        server.send(
            200,
            "text/plain",
            "OK"
        );
    }
    else
    {
        Serial.println(
            "Queue Full"
        );

        server.send(
            500,
            "text/plain",
            "Queue Full"
        );
    }
}

// =========================
// STATUS API
// =========================

void handleStatus()
{
    String json = "{";

    json += "\"wifi\":\"";

    json +=
        (WiFi.status() == WL_CONNECTED)
        ? "connected"
        : "disconnected";

    json += "\",";

    json += "\"ip\":\"";

    json +=
        WiFi.localIP().toString();

    json += "\",";

    json += "\"servo1_busy\":";

    json +=
        servoControl1.busy
        ? "true"
        : "false";

    json += ",";

    json += "\"servo2_busy\":";

    json +=
        servoControl2.busy
        ? "true"
        : "false";

    json += "}";

    server.send(
        200,
        "application/json",
        json
    );
}

// =========================
// SETUP SERVER
// =========================

void setupWebServer()
{
    server.on(
        "/",
        handleRoot
    );

    server.on(
        "/save",
        handleSave
    );

    server.on(
        "/color",
        handleColor
    );

    server.on(
        "/status",
        handleStatus
    );

    server.begin();

    Serial.println(
        "Web Server Started"
    );
}