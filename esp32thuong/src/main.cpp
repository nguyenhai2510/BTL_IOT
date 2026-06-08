#include <Arduino.h>
#include "config/Config.h"
#include "core/SharedData.h"
#include "core/Tasks.h"
#include "client/WifiClient.h"
#include "client/UDPClient.h"
#include "device/ServoDevice.h"
#include "device/IRDevice.h"
#include "server/WebServerManager.h"
void setup()
{
    Serial.begin(115200);

    Serial.println();
    Serial.println("System Starting...");
    initSharedData();
    initIRSensor();
    initServos();

    connectWiFi();

    initUDP();


    setupWebServer();

    xTaskCreatePinnedToCore(
        webTask,
        "WebTask",
        4096,
        NULL,
        1,
        NULL,
        0
    );

    xTaskCreatePinnedToCore(
        irTask,
        "IRTask",
        2048,
        NULL,
        3,
        NULL,
        1
    );

    xTaskCreatePinnedToCore(
        decisionTask,
        "DecisionTask",
        4096,
        NULL,
        2,
        NULL,
        1
    );

    xTaskCreatePinnedToCore(
        servoTask,
        "ServoTask",
        2048,
        NULL,
        2,
        NULL,
        1
    );

    Serial.println("System Ready");
}


void loop()
{
    vTaskDelay(
        portMAX_DELAY
    );
}