#include "WifiClient.h"

#include "../config/Config.h"

// =========================
// CONNECT WIFI
// =========================

void connectWiFi()
{
    WiFi.mode(WIFI_STA);

    WiFi.begin(
        ssid,
        password
    );

    WiFi.setSleep(false);

    Serial.print("Connecting WiFi");

    unsigned long startAttempt = millis();

    while (WiFi.status() != WL_CONNECTED)
    {
        delay(500);

        Serial.print(".");

        if (millis() - startAttempt > 15000)
        {
            Serial.println();
            Serial.println("WiFi Connection Timeout");

            ESP.restart();
        }
    }

    Serial.println();
    Serial.println("WiFi Connected");

    Serial.print("IP Address: ");

    Serial.println(
        WiFi.localIP()
    );
}

// =========================
// CHECK WIFI
// =========================

void checkWiFi()
{
    if (WiFi.status() == WL_CONNECTED)
    {
        return;
    }

    Serial.println("WiFi Lost");

    WiFi.disconnect();

    WiFi.begin(
        ssid,
        password
    );

    unsigned long startAttempt = millis();

    while (WiFi.status() != WL_CONNECTED)
    {
        delay(500);

        Serial.print(".");

        if (millis() - startAttempt > 10000)
        {
            Serial.println();
            Serial.println("Reconnect Failed");

            ESP.restart();
        }
    }

    Serial.println();
    Serial.println("WiFi Reconnected");

    Serial.print("IP Address: ");

    Serial.println(
        WiFi.localIP()
    );
}