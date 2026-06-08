#include "SharedData.h"

#include "../config/Config.h"

// =========================
// GLOBAL VARIABLES
// =========================

QueueHandle_t productQueue = nullptr;

SemaphoreHandle_t colorMutex = nullptr;

char servo1Color[16] = "red";

char servo2Color[16] = "blue";

// =========================
// INIT
// =========================

void initSharedData()
{
    if (colorMutex == nullptr)
    {
        colorMutex = xSemaphoreCreateMutex();
    }

    if (productQueue == nullptr)
    {
        productQueue = xQueueCreate(
            QUEUE_SIZE,
            sizeof(ProductData)
        );
    }
}