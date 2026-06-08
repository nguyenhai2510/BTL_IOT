#include "IRDevice.h"

#include "../config/Config.h"
#include "../client/UDPClient.h"

// =========================
// VARIABLES
// =========================

volatile unsigned long lastIRTrigger = 0;

// =========================
// INIT IR SENSOR
// =========================

void initIRSensor()
{
    pinMode(
        IR_PIN,
        INPUT_PULLUP
    );

    Serial.println(
        "IR Sensor Initialized"
    );
}

// =========================
// IR TASK
// =========================

void irTask(void *pv)
{
    bool lastState = HIGH;

    while (true)
    {
        bool currentState =
            digitalRead(IR_PIN);

        unsigned long now =
            millis();

        if (
            lastState == HIGH &&
            currentState == LOW &&
            now - lastIRTrigger > IR_COOLDOWN
        )
        {
            lastIRTrigger = now;

            Serial.println(
                "OBJECT DETECTED"
            );

            sendUDPDetect();
        }

        lastState = currentState;

        vTaskDelay(
            2 / portTICK_PERIOD_MS
        );
    }
}