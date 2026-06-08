#include "Tasks.h"
#include "../client/WifiClient.h"
#include "../server/WebServerManager.h"
#include "../core/SharedData.h"
#include "../device/ServoDevice.h"
#include <cstring>

// =========================
// WEB TASK
// =========================

void webTask(void *pv)
{
    while (true)
    {
        server.handleClient();

        checkWiFi();

        vTaskDelay(
            2 / portTICK_PERIOD_MS
        );
    }
}

// =========================
// DECISION TASK
// =========================

void decisionTask(void *pv)
{
    ProductData data;

    while (true)
    {
        if (
            xQueueReceive(
                productQueue,
                &data,
                portMAX_DELAY
            ) == pdTRUE
        )
        {
            char c1[16];

            char c2[16];

            xSemaphoreTake(
                colorMutex,
                portMAX_DELAY
            );

            strcpy(
                c1,
                servo1Color
            );

            strcpy(
                c2,
                servo2Color
            );

            xSemaphoreGive(
                colorMutex
            );

            Serial.print(
                "Receive: "
            );

            Serial.println(
                data.color
            );

            if (
                strcmp(
                    data.color,
                    c1
                ) == 0 &&
                !servoControl1.busy
            )
            {
                Serial.println(
                    "Servo 1 Start"
                );

                startServo(
                    servoControl1
                );
            }
            else if (
                strcmp(
                    data.color,
                    c2
                ) == 0 &&
                !servoControl2.busy
            )
            {
                Serial.println(
                    "Servo 2 Start"
                );

                startServo(
                    servoControl2
                );
            }
            else
            {
                Serial.println(
                    "No Match"
                );
            }
        }
    }
}

// =========================
// SERVO TASK
// =========================

void servoTask(void *pv)
{
    while (true)
    {
        updateServo(
            servoControl1
        );

        updateServo(
            servoControl2
        );

        vTaskDelay(
            5 / portTICK_PERIOD_MS
        );
    }
}