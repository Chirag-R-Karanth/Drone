const {CPU,avrInstruction}=require('../.tools/node_modules/avr8js');
const bytes=require('fs').readFileSync('.tools/test.bin');
const cpu=new CPU(new Uint16Array(Uint8Array.from(bytes).buffer));
while(cpu.cycles<50000000) {
  if(cpu.progMem[cpu.pc]===0xcfff) {
    if(cpu.data[24]) throw Error('Check failed on line '+cpu.data[24]);
    console.log('AVR tests passed'); process.exit(0);
  }
  avrInstruction(cpu);
}
throw Error('Timeout');
