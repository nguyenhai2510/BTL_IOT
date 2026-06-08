#pragma once

#include <Arduino.h>
#include <ESP32Servo.h>

// =========================
// SERVO STATE
// =========================

enum ServoState
{
    SERVO_IDLE,
    SERVO_WAITING,
    SERVO_PUSHING,
    SERVO_RETURNING
};

// =========================
// SERVO CONTROL
// =========================

typedef struct
{
    Servo* servo;
    ServoState state;
    unsigned long actionTime;
    bool busy;
}
ServoControl;

// =========================
// GLOBAL CONTROLS
// =========================

extern ServoControl servoControl1;

extern ServoControl servoControl2;

// =========================
// FUNCTIONS
// =========================

void initServos();

void startServo(
    ServoControl &sc
);

void updateServo(
    ServoControl &sc
);