#include "UDPClient.h"

#include "../config/Config.h"

// =========================
// UDP INSTANCE
// =========================

WiFiUDP udp;

// =========================
// INIT UDP
// =========================

void initUDP()
{
    udp.begin(UDP_PORT);

    Serial.print("UDP Started On Port ");

    Serial.println(UDP_PORT);
}

// =========================
// SEND DETECT MESSAGE
// =========================

void sendUDPDetect()
{
    udp.beginPacket(
        PYTHON_IP,
        UDP_PORT
    );

    udp.print("DETECT");

    udp.endPacket();

    Serial.println("[UDP] DETECT");
}