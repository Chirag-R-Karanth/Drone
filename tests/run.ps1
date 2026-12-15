$bin="$env:LOCALAPPDATA\Arduino15\packages\arduino\tools\avr-gcc\7.3.0-atmel3.6.1-arduino7\bin"
& "$bin\avr-g++.exe" -mmcu=atmega328p -Os -std=c++11 tests/control.cpp -o .tools/test.elf -lm
if ($LASTEXITCODE) {throw "Compile failed"}
& "$bin\avr-objcopy.exe" -O binary -R .eeprom .tools/test.elf .tools/test.bin
if ($LASTEXITCODE) {throw "Conversion failed"}
node tests/run.cjs
if ($LASTEXITCODE) {throw "Tests failed"}
