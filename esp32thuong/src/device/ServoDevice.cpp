#include "ServoDevice.h"

#include "../config/Config.h"

// =========================
// SERVO OBJECTS
// =========================

Servo servo1;

Servo servo2;

// =========================
// CONTROL OBJECTS
// =========================

ServoControl servoControl1;

ServoControl servoControl2;

// =========================
// INIT SERVOS
// =========================

void initServos()
{
    servo1.attach(
        SERVO1_PIN
    );

    servo2.attach(
        SERVO2_PIN
    );

    servo1.write(
        HOME_ANGLE
    );

    servo2.write(
        HOME_ANGLE
    );

    servoControl1 =
    {
        &servo1,
        SERVO_IDLE,
        0,
        false
    };

    servoControl2 =
    {
        &servo2,
        SERVO_IDLE,
        0,
        false
    };

    Serial.println(
        "Servos Initialized"
    );
}

// =========================
// START SERVO
// =========================

void startServo(
    ServoControl &sc
)
{
    if (sc.busy)
    {
        return;
    }

    sc.busy = true;

    sc.state = SERVO_WAITING;

    sc.actionTime = millis();
}

// =========================
// UPDATE SERVO
// =========================

void updateServo(
    ServoControl &sc
)
{
    if (!sc.busy)
    {
        return;
    }

    unsigned long now = millis();

    switch (sc.state)
    {
        case SERVO_WAITING:

            if (
                now - sc.actionTime >= SERVO_DELAY
            )
            {
                sc.servo->write(
                    PUSH_ANGLE
                );

                sc.state = SERVO_PUSHING;

                sc.actionTime = now;

                Serial.println(
                    "SERVO PUSH"
                );
            }

            break;

        case SERVO_PUSHING:

            if (
                now - sc.actionTime >= PUSH_TIME
            )
            {
                sc.servo->write(
                    HOME_ANGLE
                );

                sc.state = SERVO_RETURNING;

                sc.actionTime = now;

                Serial.println(
                    "SERVO RETURN"
                );
            }

            break;

        case SERVO_RETURNING:

            if (
                now - sc.actionTime >= RETURN_TIME
            )
            {
                sc.state = SERVO_IDLE;

                sc.busy = false;

                Serial.println(
                    "SERVO IDLE"
                );
            }

            break;

        default:
            break;
    }
}