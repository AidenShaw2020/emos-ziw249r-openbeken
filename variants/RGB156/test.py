from pathlib import Path
import sys
src=Path(sys.argv[1])/'src/driver'
s=(src/'drv_sm16703P.c').read_text()
spi=(src/'drv_spiLED.c').read_text()
Path('test.c').write_text('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef uint8_t byte;
static byte buf[4*189+4];
static struct { int ready; byte *buf; int ofs; } spiLED = {1,buf,2};
''' + spi[spi.index('static uint8_t data_translate'):spi.index('spiLED_t spiLED')].split('#if PLATFORM_ESPIDF')[0].split('#if PLATFORM_XRADIO')[0] + s[s.index('static byte logicalRGB'):s.index('void SM16703P_SetLEDCount')] + '''
int main(void){
 frameBytes=189;
 for(unsigned i=0;i<189;i++){
  unsigned prev=0;
  for(unsigned v=0;v<=255;v++){
   SM16703P_setByte(i,v);
   unsigned actual=reverse_translate_byte(buf+2+i*4);
   assert(actual==(unsigned)(v*156.0/255.0+0.5) && actual>=prev && actual<=156);
   assert(SM16703P_GetByte(i)==v);
   prev=actual;
  }
 }
 for(unsigned i=0;i<189;i++){
  assert(reverse_translate_byte(buf+2+i*4)==156);
  SM16703P_setByte(i,SM16703P_GetByte(i));
  assert(reverse_translate_byte(buf+2+i*4)==156);
 }
 SM16703P_setByte(189,255); SM16703P_setByte(-1,255);
 assert(buf[0]==0 && buf[759]==0);
}
''')
