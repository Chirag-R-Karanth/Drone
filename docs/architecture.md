# System architecture

~~~mermaid
flowchart LR
  IMU[MPU-6050] -->|I2C| U[Uno R3]
  RX[Receiver] -->|i-BUS| U
  U --> F[Complementary tilt]
  F --> C[Angle and rate loops]
  C --> M[Mixer]
  M --> G{Mode and arm checks}
  G -->|Active modes only| ESC[ESC signal pins]
  F -->|Bench stream| USB[Read-only dashboard]
  USB --> CSV[CSV replay]
  CSV --> K[Kalman comparison]
  B[3S pack] --> P[Distribution board]
  P --> ESCs[Motor power]
  P --> R[5V UBEC]
  R -->|USB power| U
~~~

Use either the computer or the regulated USB supply. Keep bench streaming separate from active output builds. The desktop simulation operates independently of the serial link.

Open index.html locally for the guided checklist and INR calculator. The site is static and can be served by GitHub Pages from main /docs. Prices are user-entered. Export your budget before leaving the page. The diagrams use the original wiring harness. See the v2 pin table before substituting the shield.
