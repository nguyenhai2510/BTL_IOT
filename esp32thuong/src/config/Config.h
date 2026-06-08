#pragma once

#include <Arduino.h>

// =========================
// WIFI
// =========================

extern const char* ssid;
extern const char* password;

// =========================
// PYTHON SERVER
// =========================

extern const char* PYTHON_IP;
extern const uint16_t UDP_PORT;

// =========================
// PINS
// =========================

#define IR_PIN 4

#define SERVO1_PIN 18
#define SERVO2_PIN 19

// =========================
// SERVO SETTINGS
// =========================

#define HOME_ANGLE 0
#define PUSH_ANGLE 90

#define SERVO_DELAY 1000
#define PUSH_TIME 500
#define RETURN_TIME 250

// =========================
// QUEUE
// =========================

#define QUEUE_SIZE 20

// =========================
// IR SENSOR
// =========================

#define IR_COOLDOWN 300