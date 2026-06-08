#pragma once

#include <Arduino.h>

#include <freertos/FreeRTOS.h>
#include <freertos/queue.h>
#include <freertos/semphr.h>

// =========================
// PRODUCT DATA
// =========================

typedef struct
{
    char color[16];
}
ProductData;

// =========================
// SHARED VARIABLES
// =========================

extern QueueHandle_t productQueue;

extern SemaphoreHandle_t colorMutex;

extern char servo1Color[16];

extern char servo2Color[16];

// =========================
// INIT
// =========================

void initSharedData();